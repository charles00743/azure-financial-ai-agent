from threading import Lock

from langchain_core.callbacks import BaseCallbackHandler


# 1. Configure illustrative model prices per million tokens
INPUT_PRICE = 0.40
OUTPUT_PRICE = 1.60
CACHED_INPUT_PRICE = 0.10


# 2. Define the token tracking callback
class TokenTracker(BaseCallbackHandler):

    def __init__(self):

        super().__init__()

        self.input_tokens = 0
        self.output_tokens = 0
        self.cached_input_tokens = 0

        self.completed_llm_calls = 0
        self.failed_llm_calls = 0
        self.missing_usage_calls = 0

        self.records = []

        self.lock = Lock()


    # 3. Capture token usage after each model invocation
    def on_llm_end(
        self,
        response,
        *,
        run_id,
        **kwargs,
    ):

        usage = None

        for generations in response.generations:

            for generation in generations:

                message = getattr(
                    generation,
                    "message",
                    None,
                )

                usage = getattr(
                    message,
                    "usage_metadata",
                    None,
                )

                if usage:
                    break

            if usage:
                break

        with self.lock:

            self.completed_llm_calls += 1

            if not usage:

                self.missing_usage_calls += 1

                return

            input_tokens = usage.get(
                "input_tokens", 0
            )

            output_tokens = usage.get(
                "output_tokens", 0
            )

            input_details = (
                usage.get("input_token_details")
                or {}
            )

            cached_tokens = input_details.get(
                "cache_read", 0
            )

            self.input_tokens += input_tokens

            self.output_tokens += output_tokens

            self.cached_input_tokens += cached_tokens

            self.records.append({
                "run_id": str(run_id),
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cached_input_tokens": cached_tokens,
            })


    # 4. Track failed model invocations
    def on_llm_error(
        self,
        error,
        **kwargs,
    ):

        with self.lock:

            self.failed_llm_calls += 1


    # 5. Estimate the observed model cost
    def calculate_cost(self):

        uncached_input = (
            self.input_tokens
            - self.cached_input_tokens
        )

        input_cost = (
            uncached_input
            * INPUT_PRICE
            / 1_000_000
        )

        cached_cost = (
            self.cached_input_tokens
            * CACHED_INPUT_PRICE
            / 1_000_000
        )

        output_cost = (
            self.output_tokens
            * OUTPUT_PRICE
            / 1_000_000
        )

        return (
            input_cost
            + cached_cost
            + output_cost
        )


    # 6. Return the usage summary
    def summary(self):

        return {
            "llm_calls": (
                self.completed_llm_calls
                + self.failed_llm_calls
            ),
            "completed_llm_calls": self.completed_llm_calls,
            "failed_llm_calls": self.failed_llm_calls,
            "missing_usage_calls": self.missing_usage_calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cached_input_tokens": self.cached_input_tokens,
            "total_tokens": (
                self.input_tokens
                + self.output_tokens
            ),
            "estimated_cost_usd": round(
                self.calculate_cost(),
                8,
            ),
            "usage_complete": (
                self.completed_llm_calls > 0
                and self.missing_usage_calls == 0
                and self.failed_llm_calls == 0
            ),
        }