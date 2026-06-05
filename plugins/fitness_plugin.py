"""
GVA 2.0 - Fitness Plugin
Workout plans, tips, and tracking.
"""

import random
from typing import Optional
from plugins import BasePlugin
from utils.logger import get_logger

logger = get_logger(__name__)

WORKOUT_PLANS = {
    "chest day": [
        "4 sets of bench press, 8 to 12 reps",
        "3 sets of incline dumbbell press, 10 reps",
        "3 sets of cable flyes, 12 reps",
        "3 sets of push ups to failure",
    ],
    "leg day": [
        "4 sets of squats, 8 to 10 reps",
        "3 sets of leg press, 12 reps",
        "3 sets of lunges, 10 reps per leg",
        "4 sets of calf raises, 20 reps",
    ],
    "back day": [
        "4 sets of pull ups or lat pulldowns, 8 to 12 reps",
        "3 sets of bent over rows, 10 reps",
        "3 sets of seated cable rows, 12 reps",
        "3 sets of face pulls, 15 reps",
    ],
    "shoulder day": [
        "4 sets of overhead press, 8 to 10 reps",
        "3 sets of lateral raises, 12 reps",
        "3 sets of front raises, 12 reps",
        "3 sets of reverse flyes, 15 reps",
    ],
    "arm day": [
        "4 sets of barbell curls, 10 reps",
        "3 sets of hammer curls, 12 reps",
        "4 sets of tricep dips, 12 reps",
        "3 sets of skull crushers, 10 reps",
    ],
    "cardio": [
        "20 minutes of interval running: 1 minute sprint, 2 minutes jog",
        "15 minutes of jump rope",
        "30 minutes of cycling at moderate pace",
    ],
    "full body": [
        "3 sets of squats, 10 reps",
        "3 sets of push ups, 15 reps",
        "3 sets of pull ups, 8 reps",
        "3 sets of dumbbell rows, 10 reps per side",
        "3 sets of planks, 45 seconds each",
    ],
}

FITNESS_TIPS = [
    "Stay hydrated! Drink water before, during, and after your workout.",
    "Progressive overload is key. Increase weight or reps each week.",
    "Sleep is when your muscles actually grow. Aim for 7 to 9 hours.",
    "Always warm up for 5 to 10 minutes before lifting to prevent injury.",
    "Aim for 0.8 to 1 gram of protein per pound of bodyweight per day.",
    "Rest days are just as important as training days for muscle recovery.",
    "Track your workouts to measure progress over time.",
    "Compound exercises like squats and deadlifts give the best results.",
    "Consistency beats intensity. Showing up every day matters most.",
    "Do not skip leg day. Strong legs are the foundation of everything.",
]


class FitnessPlugin(BasePlugin):
    name         = "fitness_plugin"
    intent_types = ["fitness"]

    def handle(self, intent, raw_text):
        # type: (dict, str) -> Optional[str]
        text = raw_text.lower()

        # Specific workout type
        for workout_name, exercises in WORKOUT_PLANS.items():
            if workout_name in text:
                if self.memory:
                    self.memory.set("last_workout", workout_name)
                    self.memory.set("favorite_workout", workout_name)
                plan = ". ".join(exercises)
                return "Here is your {} plan: {}.".format(workout_name, plan)

        # Tip request
        if any(w in text for w in ("tip", "advice", "suggest", "recommend")):
            return "Fitness tip: " + random.choice(FITNESS_TIPS)

        # Log completed workout
        if any(w in text for w in ("finished", "completed", "done with", "logged")):
            if self.memory:
                self.memory.set("last_workout_status", "completed")
            return "Great work! Workout logged. Rest up and recover well!"

        # Suggest based on memory
        if self.memory:
            fav = self.memory.get("favorite_workout")
            if fav and fav in WORKOUT_PLANS:
                exercises = WORKOUT_PLANS[fav][:3]
                return (
                    "Based on your preference for {}, here is a quick plan: ".format(fav)
                    + ". ".join(exercises) + "."
                )

        # Default
        available = ", ".join(WORKOUT_PLANS.keys())
        return (
            "I can give workout plans for: {}. "
            "Just say the workout name like: Show me a chest day workout.".format(available)
        )
