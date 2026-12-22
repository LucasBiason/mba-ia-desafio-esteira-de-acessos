from fastapi import APIRouter, Path, Request, Response

from ..controllers.__RESOURCE___controller import __RESOURCE_CLASS__Controller
from ..schemas.__RESOURCE___create import __RESOURCE_CLASS__Create
from ..schemas.__RESOURCE___read import __RESOURCE_CLASS__Read
from ..schemas.__RESOURCE___update import __RESOURCE_CLASS__Update


def create_router(repository_factory) -> APIRouter:
    router = APIRouter(prefix="/__RESOURCE_PLURAL__", tags=["__RESOURCE_PLURAL__"])
    controller = __RESOURCE_CLASS__Controller(repository_factory)

    @router.post("", response_model=__RESOURCE_CLASS__Read, status_code=201)
    def create(request: Request, data: __RESOURCE_CLASS__Create):
        return controller.create(request.state.user, data)

    @router.get("", response_model=list[__RESOURCE_CLASS__Read])
    def list_records(request: Request):
        return controller.list(request.state.user)

    @router.get("/{identity}", response_model=__RESOURCE_CLASS__Read)
    def read(request: Request, identity: int = Path(gt=0)):
        return controller.read(request.state.user, identity)

    @router.put("/{identity}", response_model=__RESOURCE_CLASS__Read)
    def update(request: Request, data: __RESOURCE_CLASS__Update, identity: int = Path(gt=0)):
        return controller.update(request.state.user, identity, data)

    @router.delete("/{identity}", status_code=204, response_class=Response)
    def delete(request: Request, identity: int = Path(gt=0)):
        controller.delete(request.state.user, identity)
        return Response(status_code=204)

    return router
