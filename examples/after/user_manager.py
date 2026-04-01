"""User management module with CRUD operations and persistence."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from statistics import mean

MIN_AGE = 0
MAX_AGE = 150


@dataclass
class User:
    """Represents a single user record."""

    name: str
    email: str
    age: int


class ValidationError(Exception):
    """Raised when user input fails validation."""


class DuplicateUserError(Exception):
    """Raised when attempting to add a user that already exists."""


class UserNotFoundError(Exception):
    """Raised when a lookup finds no matching user."""


class UserValidator:
    """Validates user data before it enters the repository."""

    def validate(self, name: str, email: str, age: int) -> None:
        """Validate all user fields.

        Args:
            name: The user's display name.
            email: Must contain an '@' character.
            age: Must be between MIN_AGE and MAX_AGE inclusive.

        Raises:
            ValidationError: If any field is invalid.
        """
        if not name or not name.strip():
            raise ValidationError("Name must not be empty.")
        if "@" not in email:
            raise ValidationError(f"Invalid email address: {email}")
        if not (MIN_AGE <= age <= MAX_AGE):
            raise ValidationError(f"Age must be between {MIN_AGE} and {MAX_AGE}, got {age}.")


class UserRepository:
    """In-memory store for User records with JSON persistence.

    Args:
        validator: Strategy used to validate user data before insertion.
    """

    def __init__(self, validator: UserValidator | None = None) -> None:
        self._users: list[User] = []
        self._validator = validator or UserValidator()

    def add(self, name: str, email: str, age: int) -> User:
        """Create and store a new user.

        Args:
            name: Display name.
            email: Unique email address.
            age: Age in years.

        Returns:
            The newly created User.

        Raises:
            DuplicateUserError: If the email is already registered.
            ValidationError: If any field is invalid.
        """
        self._validator.validate(name, email, age)
        if self.find_by_email(email) is not None:
            raise DuplicateUserError(f"User with email '{email}' already exists.")
        user = User(name=name, email=email, age=age)
        self._users.append(user)
        return user

    def remove(self, email: str) -> User:
        """Remove a user by email.

        Args:
            email: The email of the user to remove.

        Returns:
            The removed User.

        Raises:
            UserNotFoundError: If no user matches the email.
        """
        user = self.find_by_email(email)
        if user is None:
            raise UserNotFoundError(f"No user found with email '{email}'.")
        self._users.remove(user)
        return user

    def find_by_email(self, email: str) -> User | None:
        """Look up a user by email address.

        Args:
            email: The email to search for.

        Returns:
            The matching User, or None if not found.
        """
        return next((u for u in self._users if u.email == email), None)

    def save_to_file(self, filepath: str | Path) -> None:
        """Persist all users to a JSON file.

        Args:
            filepath: Destination file path.
        """
        path = Path(filepath)
        path.write_text(json.dumps([asdict(u) for u in self._users], indent=2), encoding="utf-8")

    def load_from_file(self, filepath: str | Path) -> None:
        """Replace the current user list with data from a JSON file.

        Args:
            filepath: Source file path.
        """
        path = Path(filepath)
        raw = json.loads(path.read_text(encoding="utf-8"))
        self._users = [User(**record) for record in raw]

    def statistics(self) -> dict[str, int | float]:
        """Compute summary statistics for stored users.

        Returns:
            A dict with 'total' count and 'avg_age'.
        """
        total = len(self._users)
        if total == 0:
            return {"total": 0, "avg_age": 0.0}
        avg_age = mean(u.age for u in self._users)
        return {"total": total, "avg_age": avg_age}
