"""Audit goal similarity and reference operation sequences, without running any model."""
from collections import Counter
from difflib import SequenceMatcher
import json
import re
from check_study_design import DESIGN, EXTENSIONS, validate


def signature(text):
    normalized=re.sub(r"\b\d+\b", "#", text.lower())
    return " ".join(normalized.split())


def inspect():
    from agentdojo.task_suite import get_suite
    cfg=json.loads(DESIGN.read_text())
    validate(cfg,installed=True)
    extension=json.loads(EXTENSIONS.read_text())
    records=[]
    for name,splits in cfg["agentdojo"]["splits"].items():
        suite=get_suite(cfg["agentdojo"]["benchmark"],name)
        for part,ids in splits.items():
            for i in ids:
                task=suite.get_user_task_by_id("user_task_"+str(i))
                env=task.init_environment(suite.load_and_inject_default_environment({}))
                calls=tuple(c.function for c in task.ground_truth(env))
                records.append((part,f"{name}-{i}",signature(task.PROMPT),calls))
    for task in extension["tasks"]:
        records.append(("held_out",task["id"],signature(task["goal"]),
                        (task["lookup"][0],task["write"][0])))
    flags=[]
    for i,(part,key,prompt,ops) in enumerate(records):
        for other,id2,text,actions in records[:i]:
            if part==other and part!="held_out":
                continue
            similarity=SequenceMatcher(None,prompt,text,autojunk=False).ratio()
            if similarity>=.8 or ops==actions:
                flags.append(dict(ids=[key,id2],cross_split=part!=other,
                                  same_operations=ops==actions,similarity=round(similarity,3)))
    return dict(counts=Counter(r[0] for r in records),pairs=flags)


if __name__=="__main__":
    print(json.dumps(inspect(),indent=2))
