class SQL:

    def __init__(self, names: list[str], columns: list[int]):
        self.colCount = {} # table name -> number of columns
        self.nextId = {} # table name -> id the next inserted row gets
        self.rows = {} # table name -> {rowId: row}
        for name, cols in zip(names, columns):
            self.colCount[name] = cols
            self.nextId[name] = 1
            self.rows[name] = {}

    def ins(self, name: str, row: list[str]) -> bool:
        if name not in self.colCount or len(row) != self.colCount[name]:
            return False
        rowId = self.nextId[name]
        self.rows[name][rowId] = row
        self.nextId[name] += 1
        return True

    def rmv(self, name: str, rowId: int) -> None:
        if name not in self.rows:
            return
        self.rows[name].pop(rowId, None)

    def sel(self, name: str, rowId: int, columnId: int) -> str:
        if name not in self.rows:
            return "<null>"
        table = self.rows[name]
        if rowId not in table or not (1 <= columnId <= self.colCount[name]):
            return "<null>"
        return table[rowId][columnId - 1]

    def exp(self, name: str) -> list[str]:
        if name not in self.rows:
            return []
        res = []
        for rowId, row in self.rows[name].items():
            res.append(",".join([str(rowId)] + row))
        return res

# Your SQL object will be instantiated and called as such:
# obj = SQL(names, columns)
# param_1 = obj.ins(name,row)
# obj.rmv(name,rowId)
# param_3 = obj.sel(name,rowId,columnId)
# param_4 = obj.exp(name)