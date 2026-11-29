class LibraryError(Exception):
    """Base class for all domain errors."""


class LoanError(LibraryError):
    pass


class ReservationError(LibraryError):
    pass
