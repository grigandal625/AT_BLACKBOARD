from typing import Dict
from typing import List
from typing import Optional
from typing import Union

from at_queue.core.at_component import ATComponent
from at_queue.core.session import ConnectionParameters
from at_queue.utils.decorators import authorized_method
from pydantic import BaseModel
from pydantic import ConfigDict


class BBItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ref: str
    value: Optional[Union[str, int, float, bool]]
    belief: Optional[Union[int, float]]
    probability: Optional[Union[int, float]]
    accuracy: Optional[Union[int, float]]


class BBItemInput(BBItem):
    belief: Optional[Union[int, float]] = None
    probability: Optional[Union[int, float]] = None
    accuracy: Optional[Union[int, float]] = None


class ATBlackBoard(ATComponent):
    _bb: Dict[str, Dict[str, dict]]

    def __init__(self, connection_parameters: ConnectionParameters, *args, **kwargs):
        super().__init__(connection_parameters, *args, **kwargs)
        self._bb = {}

    @authorized_method
    async def set_item(
        self,
        ref: str,
        value: Optional[Union[str, int, float, bool]] = None,
        belief: Optional[Union[int, float]] = None,
        probability: Optional[Union[int, float]] = None,
        accuracy: Optional[Union[int, float]] = None,
        auth_token: str = None,
        **kwargs,
    ) -> BBItem:
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id
        dir = self._bb.get(dir_key, {})

        if value is None:
            dir.pop(ref, None)
            self._bb[dir_key] = dir
            return self.empty_item

        item: Dict = {}
        item["ref"] = ref
        item["value"] = value
        item["belief"] = belief
        item["probability"] = probability
        item["accuracy"] = accuracy
        item.update(kwargs)

        dir[ref] = item
        self._bb[dir_key] = dir
        return item

    @authorized_method
    async def set_items(self, items: List[BBItemInput], auth_token: str = None) -> List[BBItem]:
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id
        dir = self._bb.get(dir_key, {})

        result: List[dict] = []
        for item in items:
            data = item.model_dump()
            ref = data["ref"]

            if data["value"] is None:
                dir.pop(ref, None)
                self._bb[dir_key] = dir
                return self.empty_item

            dir[ref] = data
            self._bb[dir_key] = dir
            result.append(data)
        return result

    @authorized_method
    async def get_item(self, ref: str, auth_token: str = None) -> BBItem:
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id

        dir = self._bb.get(dir_key, {})
        item = dir.get(ref)
        if item is None:
            return self.empty_item
        return item

    @authorized_method
    async def get_items(self, refs: List[str], auth_token: str = None) -> List[BBItem]:
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id

        result = []

        for ref in refs:
            dir = self._bb.get(dir_key, {})
            item = dir.get(ref)
            if item is None:
                result.append(self.empty_item)
            result.append(item)
        return result

    @authorized_method
    async def get_all_items(self, auth_token: str = None) -> List[BBItem]:
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id
        dir = self._bb.get(dir_key, {})
        return list(dir.values())

    @authorized_method
    async def clear(self, auth_token: str = None):
        auth_token = auth_token or "default"
        auth_token_or_user_id = await self.get_user_id_or_token(auth_token, raize_on_failed=False)
        dir_key = auth_token_or_user_id

        self._bb[dir_key] = {}

        return True

    @property
    def empty_item(self):
        item: Dict = {}
        item["ref"] = None
        item["value"] = None
        item["belief"] = None
        item["probability"] = None
        item["accuracy"] = None
        return item
