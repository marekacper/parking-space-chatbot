import statistics
import time

from src.retrieval import search_docs

QUESTIONS = [
    ("My motorbike, can it park there?", "allowed_vehicles.md"),
    ("Is a camper with a trailer okay?", "allowed_vehicles.md"),
    ("Can I charge my electric car while parked?", "allowed_vehicles.md"),
    ("What time does the service desk close on Fridays?", "working_hours.md"),
    ("I will arrive at 3 a.m., can I still get in?", "working_hours.md"),
    ("Can I pay by card when I leave?", "faq_payments.md"),
    ("What happens if I stay longer than I booked?", "rules.md"),
    ("Is the parking responsible for things stolen from my car?", "rules.md"),
    ("I want my booking removed, is it free?", "faq_cancellation.md"),
    ("Can I move my booking to next week?", "faq_cancellation.md"),
    ("How do I get there from the metro?", "location_and_directions.md"),
    (
        "How many spaces are there, and are some for disabled drivers?",
        "general_info.md",
    ),
    ("What do you need from me to book a space?", "reservation_process.md"),
    ("How do I find out if my booking was approved?", "reservation_process.md"),
]

HARD_QUESTIONS = [
    ("My SUV is 2.3 meters wide, will it fit?", "allowed_vehicles.md"),
    ("I drive a delivery van that weighs about four tons", "allowed_vehicles.md"),
    ("We come with a school coach for a trip", "allowed_vehicles.md"),
    ("Is there anyone watching the cars at night?", "general_info.md"),
    ("My flight lands after midnight, can I pick up my car then?", "working_hours.md"),
    ("I only have banknotes on me, can I settle up at midnight?", "faq_payments.md"),
    ("Can I prepay online before I arrive?", "faq_payments.md"),
    ("Do I owe anything if the administrator declines my request?", "faq_payments.md"),
    (
        "The system says my request is waiting, do I already have a spot?",
        "reservation_process.md",
    ),
    ("Can I reserve a space for six weeks from now?", "reservation_process.md"),
    (
        "I would like to stay twenty days in a row, is that possible?",
        "reservation_process.md",
    ),
    (
        "I booked three hours but my meeting ended two hours early, do I get money back?",
        "faq_cancellation.md",
    ),
    ("I need to change the end time of my booking", "faq_cancellation.md"),
    ("If I am ten minutes late leaving, will I pay extra?", "rules.md"),
    ("Which street do I turn into to enter?", "location_and_directions.md"),
    ("Is the parking inside a building?", "location_and_directions.md"),
]


def evaluate(questions=QUESTIONS, k=5):
    hit_at_1 = 0
    hit_at_k = 0
    precision_sum = 0
    times = []
    for question, expected in questions:
        start = time.perf_counter()
        results = search_docs(question, limit=k)
        times.append(time.perf_counter() - start)
        files = [r["source"] for r in results]
        precision_sum += files.count(expected) / k
        if files[0] == expected:
            hit_at_1 += 1
        else:
            print("MISS@1:", expected, files, question)
        if expected in files:
            hit_at_k += 1
    total = len(questions)
    print(f"hit@1: {hit_at_1}/{total}")
    print(f"hit@{k}: {hit_at_k}/{total}")
    print(f'precision@{k}: {precision_sum / total:.2f}')
    print(
        f"latency mean: {statistics.mean(times):.2f}s, "
        f"median: {statistics.median(times):.2f}s, "
        f"max: {max(times):.2f}s"
    )


if __name__ == "__main__":
    print("Easy set")
    evaluate(QUESTIONS, k=5)
    print("Hard set")
    evaluate(HARD_QUESTIONS, k=5)
