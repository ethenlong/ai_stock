
class TechnicalIndicators:
    day_50_SMA: str
    day_200_SMA: str
    RSI_14_day: float
    MACD: dict


class Response:
    current_price: str
    current_time: str
    sentiment_score: int
    key_events: list[str]
    technical_indicators: TechnicalIndicators
    trading_signal: str
    comprehensive_reasoning: str

    def parse_response(self, response_text):
        import json
        try:
            data = json.loads(response_text)
            self.current_price = data.get("current_price", "")
            self.current_time = data.get("current_time", "")
            self.sentiment_score = data.get("sentiment_score", 0)
            self.key_events = data.get("key_events", [])
            tech_indicators = data.get("technical_indicators", {})
            self.technical_indicators = TechnicalIndicators()
            self.technical_indicators.day_50_SMA = tech_indicators.get("50_day_SMA", "")
            self.technical_indicators.day_200_SMA = tech_indicators.get("200_day_SMA", "")
            self.technical_indicators.RSI_14_day = tech_indicators.get("RSI_14_day", 0.0)
            self.technical_indicators.MACD = tech_indicators.get("MACD", {})
            self.trading_signal = data.get("trading_signal", "")
            self.comprehensive_reasoning = data.get("comprehensive_reasoning", "")
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
        except Exception as e:
            print(f"Error parsing response: {e}")

