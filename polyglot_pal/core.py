from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Callable, Dict


@dataclass
class Tool:
    name: str
    desc: str
    fn: Callable[[dict], dict]


class Agent:
    async def run(self, tools: Dict[str, Tool], task: str) -> dict:
        steps = []
        if "translate" in task.lower():
            steps.append(
                {"translate": tools["translate"].fn({"text": task, "target": "EN-US"})}
            )
        if "search" in task.lower():
            steps.append({"search": tools["search"].fn({"q": task})})
        if "summarize" in task.lower():
            steps.append({"summarize": tools["summarize"].fn({"text": task})})
        return {"session": str(uuid.uuid4()), "task": task, "steps": steps}
