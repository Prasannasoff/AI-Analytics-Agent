from app.llm.provider import LLMProvider


class AnalyticsAgent:

    def __init__(self):
        self.llm_provider = LLMProvider()

    def analyze(self, prompt):

        return self.llm_provider.generate(prompt)