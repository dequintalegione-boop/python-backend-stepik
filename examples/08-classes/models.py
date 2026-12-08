from dataclasses import dataclass, field


@dataclass
class Session:
    code: str
    capacity: int
    participants: list[str] = field(default_factory=list)

    @property
    def free(self) -> int:
        return max(0, self.capacity - len(self.participants))


@dataclass
class Schedule:
    sessions: list[Session]

    def by_code(self, code: str) -> Session:
        for session in self.sessions:
            if session.code == code:
                return session
        raise KeyError(code)


if __name__ == "__main__":
    schedule = Schedule([Session("Y01", 3, ["Анна"])])
    print(schedule.by_code("Y01").free)
