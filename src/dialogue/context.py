"""Conversation memory handling (L5) used by the dialogue manager.

This mixin holds everything that reads or writes the saved conversation state:
  - remembering the month / category / last topic after a successful answer
  - asking for a missing value and finishing the job on the next turn (pending question)
  - filling gaps in a follow-up ("what about groceries?", "and november?")
  - the three budget handlers that use the saved budgets (set, check, show)
The dialogue manager (dialogue_manager.py) mixes this class in. It provides self.memory,
self.router, self.trace, self.handlers, self._call and self._stop.
"""
from src.dialogue import responses
from src.tools.validators import ToolError

FOLLOWUP_INTENTS = ("monthly_summary", "category_breakdown", "top_expenses",
                    "compare_months", "check_budget", "list_transactions",
                    "payment_breakdown")


class ConversationMemory:
    # ---------- remembered state ----------

    def _remember(self, intent, month=None, category=None):
        self.memory.set_context("last_intent", intent)
        if month:
            self.memory.set_context("month", month)
        if category:
            self.memory.set_context("category", category)

    def _ask(self, question, intent, slots):
        """Ask for a missing value. Keep what we already know so the next turn can finish the job."""
        self.memory.set_context("pending_intent", intent)
        if intent == "set_budget" and not slots.category:
            self.memory.set_context("category", None)   # don't guess a budget category
        if slots.category:
            self.memory.set_context("category", slots.category)
        if slots.months:
            try:
                self.router.call("monthly_summary", month=slots.months[0])
                self.memory.set_context("month", slots.months[0])
            except ToolError:
                pass  # bad month: don't remember it
        self.trace["status"] = "needs_info"
        return question

    def _month(self, slots):
        """Month from the sentence, otherwise the one we were talking about."""
        if slots.months:
            return slots.months[0]
        return self.memory.get_context("month")

    def _category(self, slots):
        return slots.category or self.memory.get_context("category")

    def _resume_pending(self, text, slots, intent, confidence):
        """If we asked the user for a missing value last turn, a short answer like "5000" or
        "groceries" continues that conversation.

        Returns (intent, confidence, reply). reply is None unless the answer didn't help and
        we have to ask the same question again.
        """
        pending = self.memory.get_context("pending_intent")
        self.memory.set_context("pending_intent", None)
        self.resuming = False
        if pending not in self.handlers:
            return intent, confidence, None
        words = len(text.split())
        if slots.any_found() and words <= 5:
            self.resuming = True
            return pending, 1.0, None
        if not slots.any_found() and words <= 3 and confidence < 0.6:
            # we asked a question and this short reply didn't answer it: ask again
            self.memory.set_context("pending_intent", pending)
            self.trace.update(intent=pending, confidence=round(confidence, 2))
            return intent, confidence, self._stop("needs_info", responses.NOT_RECOGNISED)
        return intent, confidence, None

    def _followup(self, slots):
        last = self.memory.get_context("last_intent")
        if last not in FOLLOWUP_INTENTS:
            # nothing to follow up on, but a bare category or month is still a clear request
            if slots.payment_method:
                self.trace["resolved_intent"] = "payment_breakdown"
                return self._payment_breakdown(slots)
            if slots.category:
                self.trace["resolved_intent"] = "category_breakdown"
                return self._category_breakdown(slots)
            if slots.months:
                self.trace["resolved_intent"] = "monthly_summary"
                return self._monthly_summary(slots)
            return self._stop("no_context", responses.NO_FOLLOWUP)
        # "what about groceries?" after a monthly summary means: groceries in that month
        if last == "monthly_summary" and slots.category:
            last = "category_breakdown"
        elif slots.payment_method and last in ("monthly_summary", "category_breakdown", "top_expenses"):
            last = "payment_breakdown"
        self.trace["resolved_intent"] = last
        return self.handlers[last](slots)

    # ---------- budget handlers (saved budgets live in the memory store) ----------

    def _set_budget(self, slots):
        # only reuse the remembered category when the user is answering our question
        category = slots.category or (self.memory.get_context("category") if self.resuming else None)
        if not category:
            return self._ask("Which category is the budget for? I track: " + responses.CATEGORY_LIST + ".",
                             "set_budget", slots)
        if slots.amount is None:
            return self._ask(f"How much should the monthly {category} budget be?", "set_budget", slots)
        result = self._call("set_budget", category=category, amount=slots.amount)
        self._remember("set_budget", category=category)
        return responses.budget_set_text(result)

    def _check_budget(self, slots):
        category = self._category(slots)
        if not category:
            return self._ask("Which category should I check? I track: " + responses.CATEGORY_LIST + ".",
                             "check_budget", slots)
        month = self._month(slots) or self.router.latest_month()
        result = self._call("check_budget", category=category, month=month)
        self._remember("check_budget", month=month, category=category)
        return responses.budget_check_text(result)

    def _show_budgets(self, slots):
        result = self._call("show_budgets")   # listing budgets doesn't change the topic
        return responses.budgets_text(result)
