"""Convex-set clearance bounds for finite optical and mechanical envelopes."""
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from audit_v1 import unit

UZ = np.array([0.0, 0.0, 1.0])


@dataclass
class Cylinder:
    center: np.ndarray
    axis: np.ndarray
    radius: float
    back: float
    front: float = 0.0

    def support(self, direction):
        axial = float(self.axis @ direction)
        radial = direction - axial * self.axis
        extent = self.back if axial >= 0 else self.front
        radial_norm = np.linalg.norm(radial)
        edge = self.radius / radial_norm * radial if radial_norm > 1e-14 else 0.0
        return self.center + extent * self.axis + edge


@dataclass
class Box:
    center: np.ndarray
    frame: np.ndarray
    half_size: np.ndarray

    def support(self, direction):
        return self.center + self.frame @ (self.half_size * np.sign(self.frame.T @ direction))


@dataclass
class OAP:
    center: np.ndarray
    frame: np.ndarray
    focal_parent: float
    x_patch: float
    radius: float
    axis: np.ndarray
    depth: float = 0.0

    def support(self, direction):
        d = self.frame.T @ direction
        linear = np.array([d[0] - d[2] * self.x_patch / (2 * self.focal_parent), d[1]])
        size = np.linalg.norm(linear)
        quadratic = -d[2] / (4 * self.focal_parent)
        rho = min(self.radius, -size / (2 * quadratic)) if quadratic < 0.0 else self.radius
        xy = rho / size * linear if size > 1e-14 else np.array([rho, 0.0])
        dz = -(2 * self.x_patch * xy[0] + xy @ xy) / (4 * self.focal_parent)
        offset = max(self.depth, 0.0) if direction @ self.axis > 0 else min(self.depth, 0.0)
        return self.center + self.frame @ np.array([*xy, dz]) + offset * self.axis

    def rim(self):
        angle = np.linspace(0, 2 * np.pi, 73)
        x, y = self.radius * np.cos(angle), self.radius * np.sin(angle)
        dz = -(2 * self.x_patch * x + x*x + y*y) / (4*self.focal_parent)
        return self.center + np.column_stack((x, y, dz)) @ self.frame.T


@dataclass
class Capsule:
    start: np.ndarray
    end: np.ndarray
    start_radius: float
    end_radius: float

    @property
    def center(self):
        return (self.start + self.end) / 2

    def support(self, direction):
        length = np.linalg.norm(direction)
        if length < 1e-14:
            return self.start
        if direction @ (self.start - self.end) + length * (self.start_radius - self.end_radius) >= 0:
            return self.start + self.start_radius / length * direction
        return self.end + self.end_radius / length * direction


def closest_simplex(points):
    """Project the origin onto the hull of at most five candidate vertices."""
    result = (np.inf, None, [])
    for size in range(1, min(4, len(points)) + 1):
        for selected in combinations(points, size):
            base = selected[0]
            offset = np.asarray(selected[1:]) - base if size > 1 else None
            if size == 1:
                point = base
                active = list(selected)
            else:
                weights, _, rank, _ = np.linalg.lstsq(offset.T, -base, rcond=None)
                coefficients = np.r_[1.0 - weights.sum(), weights]
                if rank < size - 1 or np.min(coefficients) < -1e-12:
                    continue
                coefficients = np.maximum(coefficients, 0.0)
                coefficients /= coefficients.sum()
                point = coefficients @ np.asarray(selected)
                active = [p for p, coeff in zip(selected, coefficients) if coeff > 1e-12]
            distance2 = point @ point
            if distance2 < result[0]:
                result = distance2, point, active
    return result[1], result[2]


def clearance(first, second, tolerance=2e-6):
    """Return certified lower and feasible upper distance bounds (within tolerance).

    Supports describe convex hulls of paraboloid blanks and these mount assumptions.
    A positive bound therefore also separates the underlying mirror substrate.
    """
    def support(direction):
        return first.support(direction) - second.support(-direction)

    axis = first.center - second.center
    if np.linalg.norm(axis) < 1e-12:
        axis = UZ
    points = [support(-unit(axis))]
    lower = 0.0
    for _ in range(160):
        point, points = closest_simplex(points)
        upper = float(np.linalg.norm(point))
        if upper < tolerance:
            return 0.0, upper
        normal = point / upper
        candidate = support(-normal)
        lower = max(lower, float(normal @ candidate))
        if upper - lower <= tolerance:
            return min(lower, upper), upper
        points.append(candidate)
    raise ArithmeticError(f"Clearance did not converge: [{lower}, {upper}]")
