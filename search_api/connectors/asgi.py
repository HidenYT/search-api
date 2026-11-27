from search_api.connectors.app import SearchAPI
from search_api.deps import get_container

container = get_container()
app = container.resolve(SearchAPI)
