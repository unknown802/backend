class SeverityService:

    @staticmethod
    def classify(score: int):

        if score < 20:
            return {
                "level": "Very Minor",
                "risk": "Low",
                "action": "Monitor periodically"
            }

        elif score < 40:
            return {
                "level": "Minor",
                "risk": "Low",
                "action": "Routine inspection recommended"
            }

        elif score < 60:
            return {
                "level": "Moderate",
                "risk": "Medium",
                "action": "Inspection by civil engineer recommended"
            }

        elif score < 80:
            return {
                "level": "Severe",
                "risk": "High",
                "action": "Urgent structural assessment required"
            }

        else:
            return {
                "level": "Critical",
                "risk": "Very High",
                "action": "Immediate structural evaluation required"
            }