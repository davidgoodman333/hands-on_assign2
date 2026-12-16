"""One module per diagram. Each has FILE_NAME and build() -> C4Page."""

from . import (
    components, context, data_flow, data_flow_id_check, logins_and_roles, network_and_hosting,
    outside_connections,
)

ALL_VIEWS = [
    context, components, data_flow, data_flow_id_check, logins_and_roles, outside_connections,
    network_and_hosting,
]
