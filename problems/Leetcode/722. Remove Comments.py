class Solution:
    def removeComments(self, source: list[str]) -> list[str]:
        openBlock = False
        res = []
        piece = []
        for comment in source:
            i = 0
            while i < len(comment):
                if openBlock:
                    # we hit a close comment
                    if i + 1 < len(comment) and comment[i:i+2] == '*/':
                        i += 2
                        openBlock = False
                        continue
                    i += 1
                    continue
                
                # we hit an open comment
                if i + 1 < len(comment) and comment[i:i+2] == '/*':
                    i += 2
                    openBlock = True
                    continue
                
                # we hit a line comment
                if i + 1 < len(comment) and comment[i:i+2] == '//':
                    break
                
                piece.append(comment[i])
                i += 1
            
            # block is still open, so the next line joins onto this piece
            if openBlock:
                continue
            if not piece:
                continue
            res.append(''.join(piece))
            piece = []
        
        return res