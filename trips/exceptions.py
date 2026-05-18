class ServiceError(Exception):
    status_code = 400
    default_detail = "Service error"

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.default_detail
        super().__init__(self.detail)


class PlaceNotFoundInExternalAPIError(ServiceError):
    status_code = 400
    default_detail = "Place was not found in external API."


class ProjectPlacesLimitExceededError(ServiceError):
    status_code = 400
    default_detail = "Project cannot contain more than 10 places."


class DuplicateProjectPlaceError(ServiceError):
    status_code = 400
    default_detail = "This place is already added to the project."


class ProjectCannotBeDeletedError(ServiceError):
    status_code = 400
    default_detail = "Project cannot be deleted because it contains visited places."