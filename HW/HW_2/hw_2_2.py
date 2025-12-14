from typing import List, Dict
from dataclasses import dataclass


# =========================
# DATA CLASSES
# =========================

@dataclass
class PrintJob:
    """Завдання 3D-друку"""
    id: str
    volume: float
    priority: int
    print_time: int


@dataclass
class PrinterConstraints:
    """Обмеження принтера"""
    max_volume: float
    max_items: int


# =========================
# CORE FUNCTION
# =========================

def optimize_printing(print_jobs: List[Dict], constraints: Dict) -> Dict:
    jobs = [PrintJob(**job) for job in print_jobs]
    printer = PrinterConstraints(**constraints)

    # Сортуємо ТІЛЬКИ за пріоритетом
    jobs.sort(key=lambda job: job.priority)

    print_order = []
    total_time = 0

    remaining_jobs = jobs[:]

    while remaining_jobs:
        current_batch = []
        current_volume = 0.0

        while remaining_jobs:
            job = remaining_jobs[0]

            if (
                current_volume + job.volume <= printer.max_volume
                and len(current_batch) < printer.max_items
            ):
                current_batch.append(job)
                current_volume += job.volume
                remaining_jobs.pop(0)
            else:
                break

        batch_time = max(job.print_time for job in current_batch)
        total_time += batch_time
        print_order.extend(job.id for job in current_batch)

    return {
        "print_order": print_order,
        "total_time": total_time
    }



# =========================
# PYTEST TESTS
# =========================

def test_same_priority():
    jobs = [
        {"id": "M1", "volume": 100, "priority": 1, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 1, "print_time": 150},
    ]

    constraints = {"max_volume": 300, "max_items": 2}

    result = optimize_printing(jobs, constraints)

    assert result["print_order"] == ["M1", "M2", "M3"]
    assert result["total_time"] == 270


def test_different_priorities():
    jobs = [
        {"id": "M1", "volume": 100, "priority": 2, "print_time": 120},
        {"id": "M2", "volume": 150, "priority": 1, "print_time": 90},
        {"id": "M3", "volume": 120, "priority": 3, "print_time": 150},
    ]

    constraints = {"max_volume": 300, "max_items": 2}

    result = optimize_printing(jobs, constraints)

    assert result["print_order"] == ["M2", "M1", "M3"]
    assert result["total_time"] == 270


def test_volume_limit():
    jobs = [
        {"id": "M1", "volume": 250, "priority": 1, "print_time": 180},
        {"id": "M2", "volume": 200, "priority": 1, "print_time": 150},
        {"id": "M3", "volume": 180, "priority": 2, "print_time": 120},
    ]

    constraints = {"max_volume": 300, "max_items": 2}

    result = optimize_printing(jobs, constraints)

    assert result["print_order"] == ["M1", "M2", "M3"]
    assert result["total_time"] == 450
