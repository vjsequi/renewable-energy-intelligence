"""Track proven part availability independently of issue time and retries."""
from datetime import timedelta
from services.calendar import utc

class Run:
    def __init__(self,identity,first_seen,issued,parts):
        if not identity or type(parts)!=int or parts<1:raise ValueError("invalid run")
        self.id=identity
        self.first_seen=utc(first_seen)
        self.issue=utc(issued) if issued else None
        self.required=parts
        self.parts={}
        self.disputed=False

    def add(self,index,available,fingerprint):
        if not fingerprint or type(index)!=int or not 1<=index<=self.required:
            raise ValueError("invalid part")
        if index in self.parts and self.parts[index][1]!=fingerprint:
            self.disputed=True
            raise ValueError("conflicting part")
        self.parts.setdefault(index,(utc(available),fingerprint))

    def usable(self,at):
        at=utc(at)
        age=at-(self.issue or self.first_seen)
        return (not self.disputed and len(self.parts)==self.required and self.first_seen<=at
            and all(t<=at for t,_ in self.parts.values()) and timedelta(0)<=age<=timedelta(hours=6))
