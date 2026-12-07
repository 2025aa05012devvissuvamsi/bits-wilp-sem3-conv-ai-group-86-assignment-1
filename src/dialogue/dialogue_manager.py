"""The dialogue manager: reads the message, decides what to do, calls a tool, replies.

The conversation-memory part (remembered month/category, pending questions, follow-ups, budget
handlers) lives in context.py and is mixed in below.

Steps for every message:
  1. clean the text and check it (empty, too long, injection)
  2. pull out slots (month, category, amount) and guess the intent
  3. fill anything missing from memory (follow-up questions)
  4. call one tool from the allowlist and build the reply from its result
"""
from src.config import CONFIDENCE_THRESHOLD, get_logger
from src.dates import previous_month
from src.dialogue import responses
from src.dialogue.context import ConversationMemory
from src.nlu.safety import clean_input, detect_threat, is_too_long, safe_for_log
from src.nlu.slots import extract_slots
from src.tools.validators import ToolError


class DialogueManager(ConversationMemory):   # memory / follow-up / budget handlers: context.py
    def __init__(self, router, memory, classifier, today):
        self.router = router
        self.memory = memory
        self.classifier = classifier
        self.today = today
        self.logger = get_logger()
        self.trace = {}
        self.resuming = False   # True when this message answers a question we asked
        # fixed intent labels -> handler. User text never decides which function runs.
        self.handlers = {
            "monthly_summary": self._monthly_summary,
            "category_breakdown": self._category_breakdown,
            "top_expenses": self._top_expenses,
            "list_transactions": self._list_transactions,
            "payment_breakdown": self._payment_breakdown,
            "compare_months": self._compare_months,
            "set_budget": self._set_budget,
            "check_budget": self._check_budget,
            "show_budgets": self._show_budgets,
            "followup": self._followup,
            "greeting": lambda slots: responses.GREETING,
            "help": lambda slots: responses.HELP,
            "thanks": lambda slots: responses.THANKS,
            "out_of_scope": lambda slots: responses.OUT_OF_SCOPE,
        }

    # ---------- main entry ----------

    def reply(self, user_text):
        self.trace = {"intent": None, "confidence": None, "tool": None, "args": None, "status": "ok"}
        text = clean_input(user_text)
        answer = self._answer(text)
        self.logger.info("intent=%s conf=%s tool=%s args=%s status=%s input=%r",
                         self.trace["intent"], self.trace["confidence"], self.trace["tool"],
                         self.trace["args"], self.trace["status"], safe_for_log(text))
        return answer

    def _answer(self, text):
        if not text:
            return self._stop("empty", responses.EMPTY)
        if is_too_long(text):
            return self._stop("too_long", responses.TOO_LONG)
        threat = detect_threat(text)
        if threat:
            return self._stop("blocked_" + threat, responses.BLOCKED[threat])

        slots = extract_slots(text, self.today)
        intent, confidence, top_two = self.classifier.predict(text)

        # a short answer to a question we asked last turn continues that conversation (context.py)
        intent, confidence, reply = self._resume_pending(text, slots, intent, confidence)
        if reply is not None:
            return reply
        if confidence < CONFIDENCE_THRESHOLD:
            self.trace.update(intent=intent, confidence=round(confidence, 2))
            return self._stop("low_confidence", responses.clarify(top_two[0], top_two[1]))

        self.trace.update(intent=intent, confidence=round(confidence, 2))
        try:
            return self.handlers[intent](slots)
        except ToolError as error:
            self.trace["status"] = "tool_error"
            return str(error)

    def _stop(self, status, message):
        self.trace["status"] = status
        return message

    # ---------- helpers ----------

    def _call(self, tool, **args):
        self.trace["tool"] = tool
        self.trace["args"] = args
        return self.router.call(tool, **args)

    # ---------- handlers ----------

    def _monthly_summary(self, slots):
        month = self._month(slots)
        if not month:
            return self._ask("Which month do you mean?", "monthly_summary", slots)
        result = self._call("monthly_summary", month=month)
        self._remember("monthly_summary", month=month)
        return responses.summary_text(result)

    def _category_breakdown(self, slots):
        category = self._category(slots)
        if not category:
            return self._ask("Which category? I track: " + responses.CATEGORY_LIST + ".",
                             "category_breakdown", slots)
        month = self._month(slots)
        if not month:
            return self._ask("Which month do you mean?", "category_breakdown", slots)
        result = self._call("category_spend", category=category, month=month)
        self._remember("category_breakdown", month=month, category=category)
        return responses.category_text(result)

    def _top_expenses(self, slots):
        month = self._month(slots)
        if not month:
            return self._ask("Which month do you mean?", "top_expenses", slots)
        result = self._call("top_expenses", month=month, n=slots.top_n or 5, category=slots.category)
        self._remember("top_expenses", month=month)
        return responses.top_text(result)

    def _list_transactions(self, slots):
        month = self._month(slots)
        if not month:
            return self._ask("Which month do you want to see?", "list_transactions", slots)
        result = self._call("list_transactions", month=month, category=slots.category,
                            payment_method=slots.payment_method)
        self._remember("list_transactions", month=month)
        return responses.list_text(result)

    def _payment_breakdown(self, slots):
        month = self._month(slots)
        if not month:
            return self._ask("Which month do you mean?", "payment_breakdown", slots)
        result = self._call("payment_spend", month=month, payment_method=slots.payment_method)
        self._remember("payment_breakdown", month=month)
        return responses.payment_text(result)

    def _compare_months(self, slots):
        if len(slots.months) >= 2:
            month_a, month_b = sorted(slots.months[:2])
        else:
            month_b = self._month(slots) or self.router.latest_month()
            month_a = previous_month(month_b)
        result = self._call("compare_months", month_a=month_a, month_b=month_b)
        self._remember("compare_months", month=month_b)
        return responses.compare_text(result)
