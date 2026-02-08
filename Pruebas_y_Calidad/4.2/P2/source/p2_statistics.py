"""
p2_statistics.py
Cálculo de medidas estadísticas básicas sin uso de librerías externas.
"""

from typing import List


def mean(data: List[float]) -> float:
    """Calcula la media."""
    return sum(data) / len(data)


def median(data: List[float]) -> float:
    """Calcula la mediana."""
    sorted_data = sorted(data)
    n = len(sorted_data)
    mid = n // 2

    if n % 2 == 0:
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2

    return sorted_data[mid]


def mode(data: List[float]) -> float:
    """Calcula la moda."""
    frequencies = {}
    for value in data:
        frequencies[value] = frequencies.get(value, 0) + 1

    return max(frequencies, key=frequencies.get)


def population_variance(data: List[float]) -> float:
    """Calcula la varianza poblacional."""
    avg = mean(data)
    return sum((x - avg) ** 2 for x in data) / len(data)


def population_std_dev(data: List[float]) -> float:
    """Calcula la desviación estándar poblacional."""
    return population_variance(data) ** 0.5


def main() -> None:
    """Función principal."""
    return


if __name__ == "__main__":
    main()
