"""AI and rules logic carried over from the Streamlit app."""
import math
import chess

VALUES={chess.PAWN:100,chess.KNIGHT:320,chess.BISHOP:335,chess.ROOK:500,chess.QUEEN:900,chess.KING:20000}
DEPTH={"Easy":1,"Medium":2,"Hard":3}
GLYPHS={"K":"♔","Q":"♕","R":"♖","B":"♗","N":"♘","P":"♙","k":"♚","q":"♛","r":"♜","b":"♝","n":"♞","p":"♟"}

def evaluate(b):
    if b.is_checkmate(): return -100000 if b.turn else 100000
    if b.is_game_over(claim_draw=True): return 0
    score=0
    queens=len(b.pieces(chess.QUEEN,True))+len(b.pieces(chess.QUEEN,False))
    for sq,p in b.piece_map().items():
        sign=1 if p.color else -1
        f,r=chess.square_file(sq),chess.square_rank(sq)
        center=3.5-(abs(f-3.5)+abs(r-3.5))/2
        pos=0
        if p.piece_type==chess.PAWN: pos=(r if p.color else 7-r)*7+center*3
        elif p.piece_type in (chess.KNIGHT,chess.BISHOP): pos=center*(9 if p.piece_type==chess.KNIGHT else 5)
        elif p.piece_type==chess.ROOK: pos=4 if (r==6 if p.color else r==1) else 0
        elif p.piece_type==chess.QUEEN: pos=center*2
        elif p.piece_type==chess.KING: pos=center*(5 if queens==0 else -5)
        score+=sign*(VALUES[p.piece_type]+pos)
    score+=4*b.legal_moves.count()*(1 if b.turn else -1)
    for color in (True,False):
        k=b.king(color)
        if k is not None:
            danger=sum(1 for x in chess.SQUARES if chess.square_distance(k,x)==1 and b.is_attacked_by(not color,x))
            score+=(-12*danger) if color else (12*danger)
    return score

def ordered(b):
    def rank(m):
        v=0
        if b.is_capture(m):
            victim=chess.PAWN if b.is_en_passant(m) else (b.piece_at(m.to_square).piece_type if b.piece_at(m.to_square) else chess.PAWN)
            attacker=b.piece_at(m.from_square)
            v+=1000+VALUES[victim]-(VALUES[attacker.piece_type] if attacker else 0)
        if m.promotion: v+=800+VALUES[m.promotion]
        b.push(m)
        if b.is_check(): v+=80
        b.pop()
        return v
    return sorted(list(b.legal_moves),key=rank,reverse=True)

def minimax(b,d,a,be,maxing,stats):
    stats["nodes"]+=1
    if d==0 or b.is_game_over(claim_draw=True): return evaluate(b),None
    bestmove=None
    if maxing:
        best=-math.inf
        for m in ordered(b):
            b.push(m); val,_=minimax(b,d-1,a,be,False,stats); b.pop()
            if val>best: best,bestmove=val,m
            a=max(a,best)
            if be<=a: stats["cutoffs"]+=1; break
        return best,bestmove
    best=math.inf
    for m in ordered(b):
        b.push(m); val,_=minimax(b,d-1,a,be,True,stats); b.pop()
        if val<best: best,bestmove=val,m
        be=min(be,best)
        if be<=a: stats["cutoffs"]+=1; break
    return best,bestmove

def ai_move(b,level):
    stats={"nodes":0,"cutoffs":0}
    _,m=minimax(b,DEPTH[level],-math.inf,math.inf,b.turn,stats)
    return m,stats

def captured(b):
    w,bl=[],[]; replay=chess.Board()
    for m in b.move_stack:
        p=replay.piece_at(m.to_square)
        if replay.is_en_passant(m): p=chess.Piece(chess.PAWN,not replay.turn)
        if p: (w if replay.turn else bl).append(p.symbol())
        replay.push(m)
    return w,bl

def status(b):
    if b.is_checkmate(): return "Checkmate — "+("Black" if b.turn else "White")+" wins."
    if b.is_stalemate(): return "Draw — stalemate."
    if b.is_insufficient_material(): return "Draw — insufficient material."
    if b.is_fivefold_repetition(): return "Draw — fivefold repetition."
    if b.is_seventyfive_moves(): return "Draw — seventy-five-move rule."
    if b.is_check(): return ("White" if b.turn else "Black")+" is in check."
    if b.can_claim_threefold_repetition(): return "Draw — threefold repetition."
    if b.can_claim_fifty_moves(): return "Draw — fifty-move rule."
    return ("White" if b.turn else "Black")+" to move."

def analyse(b):
    if b.is_game_over(claim_draw=True): return status(b)
    m,stats=ai_move(b,"Medium")
    if not m: return "No legal move."
    san=b.san(m); cp=b.copy(); cp.push(m)
    extra=" Checkmate!" if cp.is_checkmate() else " Check." if cp.is_check() else ""
    return f"Suggested move: {san}.{extra} Engine searched {stats['nodes']:,} nodes."
