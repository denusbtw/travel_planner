class ProjectError(Exception):
    pass


class ProjectCannotBeDeletedError(ProjectError):
    pass


class ProjectPlacesLimitExceededError(Exception):
    pass


class DuplicateProjectPlaceError(Exception):
    pass


class PlaceNotFoundInExternalAPIError(Exception):
    pass
