"""TẬP 1 - NGƯỜI THỔI SÁO: mười cảnh, viết như kịch bản có chỉ đạo diễn xuất.

Biểu cảm: 1 thường, 2 vui, 3 dịu dàng, 4 buồn, 5 khóc, 6 giận, 7 ngạc nhiên, 8 lo lắng, 9 trúng đòn, 10 choáng.
Lời trong ngoặc cx là ghi chú cảm xúc cho lồng tiếng.
"""
import math

import dao_cu as DC
from chieu_thuc import (CAM, HONG, VANG, XANH, burst, darkness, dizzy, dust, ell, explosion, flash, iris, pink_streak, prop_blur, ring, shuttle,
                        speed_lines, star_pts, stuck_stars, swoosh, vector_field)
from dien_vien import G, POSE
from ve_gp import INK, Path
from xuong import Canh, Dam, ik

# tư thế thêm cho tập này
A1, A2 = ik(195, 187, 184, -76), ik(195, 187, 118, -52)
POSE.update({
    "thoi": dict(lean=2, hd=0, rot=0, a=A1, b=A2, p=(96, 94), q=(82, 86)),
    "che": dict(lean=0, hd=0, rot=0, a=(184, 176), b=(-4, 4), p=(104, 100), q=(76, 82)),
    "chi": dict(lean=6, hd=0, rot=0, a=(100, 95), b=(-8, -4), p=(100, 98), q=(78, 84)),
    "khoanh": dict(lean=-3, hd=0, rot=0, a=(70, -20), b=(100, 170), p=(96, 94), q=(82, 86)),
    "quy": dict(lean=16, hd=12, rot=0, a=(80, 60), b=(75, 50), p=(60, 172), q=(30, 150)),
    "nam": dict(lean=0, hd=0, rot=-90, a=(100, 100), b=(80, 80), p=(90, 90), q=(88, 90)),
    "cam": dict(lean=2, hd=4, rot=0, a=(84, 4), b=(84, 6), p=(96, 94), q=(82, 86)),
    "vay": dict(lean=0, hd=0, rot=0, b=(-50, -85)),
    "cui": dict(lean=22, hd=22, rot=0, a=(80, 76), b=(76, 70), p=(94, 94), q=(84, 86)),
})


def quet(S, x0, x1, w=2700):
    """Máy quay lia."""
    S.toan(x0, w, push=(x1, w))


def dap_cau(S, VB, b, tx, ty, n, cong=0):
    """Smash đập một quả cầu từ mặt vợt tới (tx, ty) trong n khung."""
    x, y = VB.st[b + 9]["w"]["rk"]
    swoosh(S.fx, b + 6, b + 13, VB)

    def path(f):
        u = (f - b - 9) / n
        return x + (tx - x) * u, y + (ty - y) * u - cong * math.sin(math.pi * u)
    shuttle(S.fx, b + 9, b + 9 + n, path, 1.1)


def tra_cau(S, VB, b):
    """Quả cầu bị tiếng sáo bẻ ngược về phía người đánh."""
    (x, y), (x2, y2) = VB.st[b + 9]["w"]["rk"], VB.st[b + 34]["w"]["chest"]

    def path(f):
        u = (f - b - 9) / 13.5
        if u <= 1:
            return x + (700 - x) * u, y + (600 - y) * u - 200 * math.sin(math.pi * u)
        return 700 + (x2 - 700) * (u - 1), 600 + (y2 - 600) * (u - 1)
    shuttle(S.fx, b + 9, b + 36, path, 1.2)


# ============================================================================================== 1
def c01():
    S = Canh("C01", "phong", ("CC", "MC", "VB"))
    CC, VB, MC = S["CC"], S["VB"], S["MC"]
    S.dat("CC", -160, 1), S.dat("VB", 520, -1, 4), S.dat("MC", 1000, -1, 6)
    DC.den(S.fx, 1, 26, S.rect, 0, 22)
    S.toan(100, 3300, push=(120, 2900))
    S.nhac("hai")
    S.nghi(.8)
    S.dan("Ngày xửa ngày xưa, ở một vương quốc đầy rồng, đầy phép thuật, và đầy hóa đơn chưa trả…", cx="kể chuyện, hóm hỉnh")
    S.dan("Có ba kẻ thất nghiệp tình cờ gặp nhau, rồi rủ nhau làm thợ săn tiền thưởng.", cx="kể chuyện")
    S.can("CC", 1250, push=.92)
    S.dang("CC", "raise", 8, bc=2), CC.to(S.t, S.t + 20, spin=6)
    S.snd("trong"), S.ghi("ten", "SPIN", 4.6, phu="thủ lĩnh thiên tài (tự phong)", color="6fd0ff")
    S.dan("Đây là Spin. Cậu tự phong mình là thủ lĩnh thiên tài. Chưa ai bỏ phiếu cả.", cx="trêu")
    S.dang("CC", "stand", 6, bc=1), CC.to(S.t, S.t + 20, spin=1.2)
    S.can("VB", 1150, push=.92)
    S.mat(4, "VB"), S.snd("trong"), S.ghi("ten", "SMASH", 5, phu="khỏe nhất, đói nhất", color="ffb14a")
    VB.osc("hd", S.t, S.t + 110, 4, 26)
    S.dan("Đây là Smash. Khỏe như mười con bò. Và ăn… cũng bằng mười con bò.", cx="trêu")
    S.can("MC", 1250, push=.92)
    S.mat(6, "MC"), S.snd("trong"), S.ghi("ten", "MOCHI", 6, phu="người duy nhất tỉnh táo", color="ff9fcb")
    MC.jitter(S.t + 50, S.t + 80, 4)
    S.dan("Còn đây là Mochi. Người duy nhất tỉnh táo trong nhóm. Nên cũng là người duy nhất hay nổi điên.", cx="trêu")

    S.toan(420, 2700)
    S.dang("CC", "spread", 8)
    S.noi("CC", "Anh em bình tĩnh! Thủ lĩnh thiên tài đã tính xong rồi. Chúng ta còn đúng… hai đồng xu!", 2, cx="hào hứng, khoe khoang", tay=False)
    S.quay(-1, "MC"), S.dang("CC", "stand", 8)
    S.noi("MC", "Một trong hai đồng là cái cúc áo!", 6, cx="gắt")
    S.noi("VB", "Ăn được không?", 1, cx="ngây ngô, thật thà")
    S.noi("CC", "Không!", 6, nghi=.05), S.noi("MC", "Không!", 6, cx="quát", nghi=.4)
    S.can("VB", 1100, push=.97)
    S.snd("bung_soi", 1.2), VB.jitter(S.t, S.t + 22, 6), S.mat(4, "VB"), S.nghi(1.0)
    S.noi("VB", "Hôm qua ăn súp cà rốt. Hôm nay ăn súp… nước lã.", 4, cx="buồn thiu")
    S.toan(560, 2700, push=1)
    S.snd("go_cua", 1.3), S.cam.shake(S.t, 26, 8), S.cam.shake(S.t + 9, 22, 8)
    for c in ("CC", "VB", "MC"):
        S.nhay(c, 70, 10), S.mat(7, c)
    S.quay(1, "CC", "VB", "MC", dt=6), S.nghi(.8)
    S.noi("CHU", "Ba tháng tiền nhà! Chiều nay không trả thì ra đường mà ngủ!", cx="quát ngoài cửa")
    S.dang("CC", "cui", 7, bc=8)
    S.noi("CC", "Dạ vâng ạ! Thủ lĩnh… đang họp ạ!", 8, cx="luống cuống, ngọt xớt", tay=False)
    S.dang("CC", "stand", 8), S.quay(-1, "MC", "VB")
    S.doi("CC", "MC", w=2150)
    S.di("MC", 760, 14)
    S.noi("MC", "Họp cái gì! Cậu nướng hết tiền vào cái cánh quạt trên mũ còn gì!", 6, cx="giận", tay=True)
    S.dang("CC", "guard", 6)
    S.noi("CC", "Đấy là… đầu tư! Xem này!", 2, cx="chống chế", tay=False)
    CC.to(S.t, S.t + 14, spin=14), S.snd("gio", 1.3), prop_blur(S.fx, CC, S.t, S.t + 110)
    S.toan(300, 2900, push=1), S.nhanh(S.t, S.t + 60)
    VB.to(S.t + 6, S.t + 14, lean=-10), VB.osc("hd", S.t, S.t + 60, 5, 6), MC.to(S.t + 6, S.t + 14, "io", b=(-20, 0), a=(200, 0), lean=8), MC.osc("lean", S.t + 8, S.t + 60, 4, 5)
    t0 = S.t + 10
    bay = lambda f: (-300 + 1060 * min(1, (f - t0) / 34) + 0 * f, 330 + 160 * math.sin((f - t0) / 6) + 480 * min(1, (f - t0) / 34) ** 2)  # noqa: E731
    S.fx.add(t0, t0 + 34, lambda p, u, f: DC.to_giay(p, *bay(f), .9, 40 * math.sin(f / 4)), "fr")
    S.snd("giay", 1, 10), S.nghi(1.9)
    S.snd("bop", 1), S.mat(7, "CC", "VB")
    mat = lambda f: (lambda q: (q[0] - 20, q[1]))(MC.pos(f, "head"))  # noqa: E731
    t1 = S.t
    S.fx.add(t0 + 35, t1 + 50, lambda p, u, f: DC.to_giay(p, *mat(f), 1.35, 3 * math.sin(f / 3)), "fr")
    CC.to(S.t, S.t + 20, spin=1.2), S.nghi(.5)
    S.noi("MC", "Ưm… ưm… cái gì dán vào mặt tôi thế này?", 6, cx="bị bịt miệng", tay=False)
    DC.the_giay(S.fx, S.t, S.t + 250, S.rect, "tre")
    ta = S.t
    S.ghi("to", "TÌM TRẺ LẠC", 9.6, dt=8, dong="LÀNG CỐI XAY", thuong="THƯỞNG 300 ĐỒNG VÀNG")
    S.noi("MC", "Tìm trẻ lạc. Làng Cối Xay. Ai tìm được, thưởng… ba trăm đồng vàng!", 7, cx="đọc, mắt sáng dần")
    S.noi("VB", "Ba trăm đồng vàng… thì được bao nhiêu cái đùi gà?", 7, cx="nín thở")
    S.noi("MC", "Đủ cho cả nhóm sống sung túc ba tháng. Kể cả cậu.", 2, cx="xúc động")
    d = S.t - ta
    S.fx.items = [(a, S.t if a == ta and b == ta + 250 else b, w, fn) for a, b, w, fn in S.fx.items]
    S.chu[-1]["f1"] = S.t
    S.can("VB", 1100)
    S.mat(5, "VB"), S.snd("lap_lanh"), S.nghi(1.2)
    S.toan(330, 2850, push=.96)
    S.dang("CC", "cheer", 8), CC.to(S.t, S.t + 10, spin=5), S.mat(2, "MC", "VB"), S.quay(-1, "MC", "VB")
    S.noi("CC", "Tìm một đứa bé thôi mà. Quá đơn giản! Nhiệm vụ này, thủ lĩnh thiên tài nhận!", 2, cx="hùng hồn", tay=False)
    S.nhay("VB", 130), S.nhay("MC", 110), S.snd("mung", .8), S.nghi(.5)
    S.dan("Quá đơn giản. Các bạn nhớ câu này nhé. Lát nữa ta sẽ cần đến nó.", cx="ranh mãnh")
    DC.den(S.fx, S.t, S.t + 110, S.rect, 12, 0)
    S.nghi(.7), S.nhac("tua"), S.ghi("tua", "NGƯỜI THỔI SÁO", 3.4, phu="TẬP 1")
    S.nghi(3.8)
    return S


# ============================================================================================== 2
def c02():
    S = Canh("C02", "duong", ("CC", "MC", "VB", "TL", "D1", "ME", "D2"))
    CC, VB, MC = S["CC"], S["VB"], S["MC"]
    S.an("TL", "D1", "ME", "D2")
    S.dat("CC", -1300, 1, 2), S.dat("MC", -1950, 1, 6), S.dat("VB", -2650, 1, 4)
    DC.den(S.fx, 1, 14, S.rect, 0, 12)
    S.nhac("hai")
    for c in ("CC", "MC", "VB"):
        S.di(c, S[c].tr["x"].at(1) + 2700, 9.5)
    S.theo("MC", 3000, 0)
    S.nghi(.6)
    S.dan("Thế là họ lên đường. Ba ngày, hai đêm, và một lần đi nhầm xuống ao.", cx="kể, hóm")
    S.noi("VB", "Sắp tới nơi chưa?", 4, cx="uể oải", tay=False)
    S.noi("MC", "Chưa đâu.", 1, cx="cố nhịn", tay=False, nghi=.7)
    S.noi("VB", "Thế bây giờ?", 4, cx="uể oải", tay=False)
    S.noi("MC", "Vẫn chưa!", 6, cx="hét", tay=False, nghi=.6)
    DC.den(S.fx, S.t - 8, S.t + 8, S.rect, 8, 8)
    # ---- làng
    S.sang("lang"), S.nhac("bi_an")
    S.dat("CC", -1150, 1, 1), S.dat("MC", -1650, 1, 1), S.dat("VB", -2150, 1, 1)
    S.dat("ME", 560, -1, 4), S.dat("TL", 1150, -1, 1), S.dat("D1", 1620, -1, 8), S.dat("D2", 2050, -1, 4)
    S.toan(-300, 3500, push=(-150, 3100))
    S.di("CC", -420, 10), S.di("MC", -900, 10), S.di("VB", -1420, 10)
    S.nghi(.5)
    S.dan("Làng Cối Xay. Nhà cửa xinh xắn, giếng nước trong veo. Chỉ thiếu đúng một thứ: tiếng trẻ con.", cx="chậm lại, hơi lạnh")
    S.nghi(.3)
    S.doi("CC", "ME", w=2300)
    S.di("ME", 220, 9), S.nghi(.6)
    S.noi("ME", "Các vị là thợ săn tiền thưởng? Ơn trời! Con trai tôi, thằng Tôm… nó mất tích ba đêm nay rồi.", 5, cx="nghẹn ngào")
    S.can("ME", 1050)
    S.noi("ME", "Tối hôm ấy tôi còn đắp chăn cho nó. Sáng ra… giường trống không.", 5, cx="nức nở")
    S.doi("CC", "ME", w=2000)
    S.dang("CC", "scratch", 8)
    S.noi("CC", "Thế cửa có bị phá không, thưa chị?", 1, cx="ra vẻ thám tử", tay=False)
    S.noi("ME", "Không. Cửa vẫn cài then. Chẳng có dấu vết gì cả.", 4)
    S.toan(-200, 2700)
    S.noi("CC", "Không phá cửa. Không giằng co. Không nhân chứng. Vậy thủ phạm chỉ có thể là…", 6, cx="hạ giọng bí hiểm", tay=False)
    S.can("CC", 1000, push=.8), S.dang("CC", "raise", 6), S.snd("trong", 1.2), S.nghi(.5)
    S.noi("CC", "Là ma! Có ma!", 7, cx="hét", tay=False, nghi=.2)
    S.toan(-450, 2300, push=1), S.nhanh(S.t, S.t + 24)
    S.di("MC", -720, 26), S.dang("MC", None, 5, 8, b=(-30, 0)), S.nghi(.45), S.snd("bop", 1.2), S.no(-470, 420, 130), S.dang("CC", "hit", 4, bc=9)
    MC.to(S.t + 6, S.t + 16, "io", "stand"), S.nghi(.8), S.dang("CC", "stand", 10, bc=8)
    S.noi("MC", "Xin lỗi chị. Đầu cậu ấy hay bị gió lùa.", 3, cx="lịch sự ngượng ngùng")
    S.toan(150, 2900), S.quay(1, "CC", "MC"), S.dang("CC", "raise", 7)
    S.noi("CC", "Khụ khụ. Để thủ lĩnh thiên tài khám nghiệm hiện trường. Smash, cậu đánh hơi xem nào!", 6, cx="lấy lại oai", tay=False)
    S.dang("CC", "stand", 8), S.di("VB", 530, 17), S.nghi(2.0)
    S.dang("VB", "cui", 8, bc=1), S.nghi(.4), S.snd("sut_sit", .6), VB.osc("hd", S.t, S.t + 30, 5, 6), S.nghi(1.2)
    S.noi("VB", "Có mùi… phô mai.", 7, cx="nghiêm túc", tay=False)
    S.noi("CC", "Phô mai? Cậu đói thì có!", 6, cx="chế giễu")
    S.noi("VB", "Đói thì lúc nào tôi chẳng đói. Nhưng đây là mùi phô mai thật.", 1, cx="thật thà", tay=False)
    S.di("MC", 330, 15), S.nghi(1.5), S.dang("MC", None, 7, hd=14, lean=12, bc=7)
    S.noi("MC", "Khoan, có dấu gì nhỏ xíu ở đây. Trông như… chân chuột.", 7, cx="chăm chú", tay=False)
    VB.set(S.t, "stand", x=-1420, F=1), MC.set(S.t, "stand", x=-720, F=1), S.can("CC", 1350, push=.95)
    S.noi("CC", "Làng quê thì có chuột là chuyện thường! Bỏ qua, bỏ qua!", 2, cx="phẩy tay")
    S.dan("Đấy. Manh mối quan trọng nhất của cả vụ án, vừa bị thủ lĩnh thiên tài gạt sang một bên.", cx="ngao ngán")
    S.toan(1150, 2700)
    S.noi("D1", "Không phải mỗi thằng Tôm đâu. Con bé nhà tôi cũng biến mất. Ngay đêm hôm sau.", 8, cx="lo sợ")
    S.noi("D2", "Cả hai đứa cháu của già. Rồi con bác thợ rèn. Con cô bán bánh…", 4, cx="run run")
    S.can("TL", 1100)
    S.noi("TL", "Mười bảy đứa rồi. Không ai thấy gì, không ai nghe gì. Chỉ biết là… đều vào ban đêm.", 1, cx="trầm, nặng nề")
    S.toan(200, 3300)
    S.mat(7, "CC", "MC", "VB")
    S.noi("MC", "Mười bảy đứa? Vậy sao tờ giấy chỉ ghi có một?", 7, cx="ngờ vực")
    S.can("TL", 1050, push=1), S["TL"].jitter(S.t + 4, S.t + 14, 5)
    S.noi("TL", "À… thì… ghi nhiều quá, sợ các vị đòi thêm tiền.", 8, cx="lúng túng, ho khan")
    S.can("MC", 1200)
    S.noi("MC", "Làng mình có từng gây thù với ai không ạ?", 6, cx="dò hỏi")
    S.toan(1500, 2300, push=1)
    S.noi("TL", "Gây thù? Không! Làng này xưa nay ăn ở tử tế, chẳng nợ ai một xu!", 7, cx="chối vội", nghi=.1)
    S.quay(1, "D1"), S["D2"].to(S.t, S.t + 8, hd=16), S.mat(8, "D1"), S.snd("coc", .8), S.nghi(1.1)
    S.doi("CC", "MC", w=1900)
    S.quay(-1, "CC")
    S.noi("MC", "Họ đang giấu chuyện gì đó. Tối nay mình ở lại canh.", 6, cx="thì thầm")
    S.can("VB", 1200)
    S.noi("VB", "Canh? Canh gì? Canh sườn à?", 2, cx="mừng rỡ", nghi=.7)
    S.doi("CC", "MC", w=2000, push=1), S.mat(1, "CC"), S.mat(6, "MC"), S.dang("CC", "scratch", 8)
    S.snd("coc", .8), S.nghi(1.2)
    DC.den(S.fx, S.t, S.t + 20, S.rect, 18, 0)
    S.nghi(.8)
    return S


# ============================================================================================== 3
def c03():
    S = Canh("C03", "lang_dem", ("CC", "VB", "MC", "T3"), mau="dem")
    CC, VB, MC, T3 = (S[c] for c in ("CC", "VB", "MC", "T3"))
    S.an("T3")
    S.dat("CC", 420, 1, 1, "crouch"), S.dat("MC", -50, 1, 1), S.dat("VB", -560, 1, 1)
    DC.den(S.fx, 1, 20, S.rect, 0, 18)
    S.nhac("bi_an")
    S.toan(300, 3400, push=(150, 2600))
    S.nghi(.6)
    S.dan("Đêm xuống. Cả làng chìm vào giấc ngủ. Chỉ còn ba kẻ rình mò, và một cái dạ dày biết hát.", cx="thì thầm kể chuyện")
    S.snd("bung_soi", .7), S.nghi(.7)
    S.toan(-60, 2700)
    S.noi("MC", "Chia ca gác nhé. Spin canh trước, tôi canh giữa, Smash canh cuối.", 1, cx="thì thầm")
    S.quay(-1, "MC")
    S.noi("VB", "Canh cuối thì có được ăn khuya không?", 2, cx="thì thầm hy vọng")
    S.noi("MC", "Không có ăn khuya!", 6, cx="gắt nhỏ")
    S.quay(1, "MC")
    S.noi("CC", "Suỵt! Trinh sát phải im lặng như bóng đêm.", 6, cx="thì thầm, ra vẻ", tay=False)
    CC.to(S.t, S.t + 6, spin=4), S.snd("cua", .55), S.nghi(1.2), CC.to(S.t, S.t + 10, spin=1.2)
    S.noi("MC", "Thế cái cánh quạt của cậu đang kêu kẽo kẹt kìa.", 6, cx="chán nản")
    S.doi("CC", "MC", w=1900)
    S.noi("CC", "Nghe đây. Ám hiệu của nhóm là tiếng cú. Hễ nghe cú kêu là xông lên!", 6, cx="thì thầm, quan trọng hóa", tay=False)
    S.noi("MC", "Ừ. Miễn là cậu đừng có…", 1, cx="thì thầm", nghi=.1)
    S.snd("cu", 1.3), S.nghi(.9)
    S.toan(300, 2700, push=1), S.nhanh(S.t, S.t + 40)
    CC.jump(S.t, S.t + 12, 170), S.dang("CC", "cheer", 5, bc=6), CC.to(S.t, S.t + 6, spin=9)
    S.noi("CC", "Tất cả xông lên!", 6, cx="hét to", tay=False, nghi=.02)
    MC.to(S.t, S.t + 6, "o", x=260, b=(-30, 0)), S.snd("bop"), S.no(420, 700, 120), S.dang("CC", "crouch", 5, bc=9), CC.to(S.t, S.t + 8, "o", x=640), S.mat(6, "MC"), CC.to(S.t, S.t + 10, spin=1.2)
    S.nghi(.35)
    S.noi("MC", "Đấy là con cú thật!", 6, cx="gằn giọng thì thầm")
    S.mat(8, "CC"), S.nghi(.3)
    # tiếng sáo xa, đứa bé mộng du
    S.nhac("sao_xa"), S.nghi(1.2)
    S.toan(1250, 2700, push=(1500, 2350))
    S.snd("cua", 1), S.dat("T3", 1420, 1, 1), T3.tr["bc"].set(S.t, 11), S.dang("T3", None, 10, a=(20, 10), b=(5, 0))
    S.nghi(1.2)
    S.di("T3", 2300, 5.0)
    d1 = Dam(S, ["L4"], 14, 1500, 3, (1392, 1392), 1, 3300, deu=True)
    d2 = Dam(S, ["L4"], 14, 1500, 4, (1262, 1262), 1, 3300, deu=True)
    for d in (d1, d2):
        d.set(1, vis=0), d.set(S.t, vis=1, x=700, nhun=1).to(S.t, S.t + 200, "l", x=1800)
    S.snd("chit", .7, 10), S.snd("buoc_chuot", 1, 6), S.nghi(1.4)
    S.can("VB", 1200), S.mat(7, "VB", "MC", "CC")
    S.noi("VB", "Chuột kìa. Chuột… đi đều bước?", 7, cx="thì thầm sửng sốt", tay=False)
    S.can("MC", 1250, push=.9)
    S.noi("MC", "Thằng bé đang ngủ! Có cái gì đó gọi nó đi. Bám theo!", 6, cx="thì thầm gấp")
    # ---- rừng
    DC.den(S.fx, S.t - 6, S.t + 8, S.rect, 6, 8)
    S.sang("rung"), S.nhac("rinh")
    S.dat("T3", 700, 1, 11), S.dang("T3", None, 1, a=(20, 10), b=(5, 0)), S.di("T3", 700 + 5 * 520, 5)
    for d in (d1, d2):
        d.set(S.t, x=300).to(S.t, S.t + 520, "l", x=300 + 5 * 520)
    S.dat("CC", -1150, 1, 6, "crouch"), S.dat("MC", -1650, 1, 6), S.dat("VB", -2200, 1, 1)
    tr = S.t
    DC.dom_dom(S.fx, tr, tr + 900, S.rect)
    S.toan(300, 3300, push=(900, 3300)), S.snd("buoc_chuot", .8), S.nghi(2.6)
    for c in ("CC", "MC", "VB"):
        S.di(c, S[c].tr["x"].at(S.t) + 1500, 9)
    S.theo("MC", 2700, 150)
    S.snd("ron_ren"), S.nghi(1.7)
    S.snd("cot", 1.3), S.no(float(VB.tr["x"].at(S.t + 1)) + 120, 1300, 90), S.nghi(.25)
    tq = S.t
    for c in ("CC", "MC", "VB"):
        a = S[c]
        x = a.tr["x"].at(tq)
        a.tr["x"].set(tq, x), a.run_.pop() if a.run_ else None
    # đứng giả làm cây
    S.toan(float(MC.tr["x"].at(tq)), 2850, push=1)
    S.dang("CC", "cheer", 3, bc=11), S.dang("VB", None, 3, bc=7, b=(-60, -85), lean=0), S.dang("MC", None, 3, bc=8, a=(235, 0), b=(-55, 0))
    S.snd("coc"), S.nghi(.7)
    S.noi("CC", "Ta là cái cây. Ta là cái cây.", 1, cx="thì thầm như thần chú", tay=False)
    S.noi("VB", "Tôi là cái cây… đói bụng.", 4, cx="thì thầm", tay=False)
    S.noi("MC", "Cây thì không biết nói!", 6, cx="rít qua kẽ răng", tay=False)
    DC.den(S.fx, S.t - 5, S.t + 7, S.rect, 5, 7)
    # ---- cầu
    S.sang("cau"), S.nhac("rinh")
    for c, x in (("CC", -1000), ("MC", -1480), ("VB", -2000)):
        S.dat(c, x, 1, 1)
    CC.set(S.t, "crouch")
    S.dat("T3", 250, 1, 11), S.dang("T3", None, 1, a=(20, 10), b=(5, 0)), S.di("T3", 3900, 4.4)
    for d in (d1, d2):
        d.set(S.t, x=-160, nhun=1).to(S.t, S.t + 150, "l", x=600)
    S.toan(100, 3500, push=(250, 3000))
    S.dan("Sâu trong rừng, có một cây cầu gỗ cũ kỹ. Và ở đó, chỉ cần một tiếng động… rất… nhỏ…", cx="hồi hộp, chậm dần")
    S.can("VB", 1000, push=.8)
    S.mat(8, "VB"), S.nghi(.5)
    S.snd("bung_soi", 2.0), VB.jitter(S.t, S.t + 40, 9), S.cam.shake(S.t, 30, 36), S.nghi(1.5)
    S.toan(400, 2700, push=1)
    S.nhac("im")
    for d in (d1, d2):
        d.tr["x"].set(S.t, d.tr["x"].at(S.t)), d.set(S.t, nhun=0), d.set(S.t + 6, F=-1)
    S.snd("chit", 1.4, 6), S.snd("trong", 1.2, 8), S.nghi(1.5)
    S.can("VB", 1150, push=1)
    S.noi("VB", "Ờ… Xin lỗi nhé.", 8, cx="lí nhí", tay=False)
    S.toan(900, 3000, push=.92)
    S.dan("Cả đàn chuột quay đầu lại. Chỉ có đứa bé… vẫn bước đi.", cx="lạnh gáy")
    S.nghi(.6)
    return S


# ============================================================================================== 4
def c04():
    S = Canh("C04", "cau", ("CH", "CC", "MC", "VB"), meo=True, mau="dem")
    CH, CC, MC, VB = (S[c] for c in ("CH", "CC", "MC", "VB"))
    MB = S.meo
    CH.cuoi.append((1, 99999, MB))
    MB.set(1, x=2600, F=-1, vis=1)
    S.dat("CC", -900, 1, 8), S.dat("MC", -1420, 1, 8), S.dat("VB", -1960, 1, 8)
    CH.set(1, "stand", F=-1).face(1, 6)
    S.nhac("quan_chuot")
    tr = Dam(S, ["L1", "L2", "L1", "L2"], 34, 2300, 11, (1290, 1425), -1, 2900)
    ph = Dam(S, ["L1", "L2"], 30, 2000, 12, (1290, 1425), 1, -5200)
    kb = Dam(S, ["L3"], 11, 2100, 13, (1300, 1410), 1, -6200)
    S.toan(300, 3300, push=(500, 3100))
    S.snd("buoc_chuot", 1.6), S.snd("trong", 1), tr.set(1, nhun=1).to(1, 60, "o", x=1500).to(60, 64, nhun=0)
    ph.set(1, nhun=1).to(10, 70, "o", x=-3100), ph.to(70, 75, nhun=0)
    S.nghi(2.4)
    S.toan(-900, 3600, push=1)
    kb.set(S.t, nhun=1.2).to(S.t, S.t + 44, "o", x=-2300).to(S.t + 44, S.t + 48, nhun=0), S.snd("chit", 1.2), S.snd("buoc_chuot", 1.4)
    S.quay(-1, "VB", dt=8), S.mat(7, "CC", "MC", "VB"), S.nghi(1.9)
    S.can("CC", 1300)
    S.noi("CC", "Chuột… mặc áo giáp. Cầm thìa. Cưỡi sóc. Tối nay ta ăn phải nấm gì thế?", 10, cx="ngẩn ngơ", tay=False)
    MB.set(S.t, x=1750, di=1).to(S.t, S.t + 60, "l", x=1330).to(S.t + 60, S.t + 66, di=0)
    S.theo(MB, 1500, -60), S.snd("meo", 1), S.nghi(2.6)
    CH.to(S.t, S.t + 5, "o", b=(0, 0), a=(-40, 0))
    S.noi("CH", "Kẻ nào to gan, dám bám theo đoàn quân của ta!", 6, cx="oai phong, giọng trẻ con", tay=False)
    S.toan(-900, 2700)
    S.quay(1, "VB")
    S.noi("CC", "Ôi… dễ thương quá.", 2, cx="tan chảy")
    S.can("CH", 620, push=.92)
    CH.jitter(S.t, S.t + 30, 4)
    S.noi("CH", "Ta không dễ thương! Ta là đại chỉ huy! Toàn quân, bắt ba tên khổng lồ! Con khỉ tóc bạc kia trước!", 6, cx="giận dỗi, hét lệnh", tay=False)
    S.toan(-1400, 2600, push=1)
    S.noi("VB", "Con khỉ nào cơ?", 1, cx="ngơ ngác", nghi=.35)
    S.quay(-1, "CC", "MC"), S.dang("CC", "chi", 6), S.dang("MC", None, 6, b=(0, 0)), S.snd("coc", .9), S.nghi(1.0)
    S.can("VB", 1000, push=.8), S.mat(6, "VB"), S.snd("tich_ngan", 1), VB.jitter(S.t + 8, S.t + 26, 6), S.nghi(1.1)
    # ------------------------------------------------ hỗn chiến
    S.nhac("tran")
    t0 = S.t
    S.toan(-1100, 3700, push=1)
    S.noi("CH", "Xung phong!", 6, cx="hô xung trận", im=True, nghi=0)
    S.quay(1, "CC", "MC"), S.quay(-1, "VB")
    tr.set(S.t, nhun=1.3).to(S.t - 10, S.t + 40, "i", x=300), ph.set(S.t, nhun=1.3), kb.set(S.t, nhun=1.4)
    S.dang("CC", "guard", 6, bc=6), S.dang("VB", "v_guard", 6, bc=6), S.dang("MC", None, 6, bc=6, lean=8, a=(150, 0), b=(20, 0))
    S.snd("buoc_chuot", 1.8), S.snd("chit", 1.4), S.nghi(1.5)
    # Spin: lốc xoáy
    S.toan(-250, 3500, push=1), S.cam.shake(S.t + 8, 26, 70)
    S.ghi("chieu", "LỐC CHONG CHÓNG", 2.2, dt=6, ai="SPIN", color="6fd0ff")
    CC.to(S.t, S.t + 8, spin=16), S.dang("CC", "spread", 7), prop_blur(S.fx, CC, S.t, S.t + 130), vector_field(S.fx, S.t, S.t + 40, S.P("CC", "hip", 60, -200), 430, 150)
    a = S.t + 8
    DC.loc(S.fx, a, a + 100, lambda f: -700 + 1100 * min(1, max(0, (f - a) / 50)) - 1500 * max(0, (f - a - 55) / 45)), S.snd("loc", 1.3, 6)
    for i, x in enumerate((-100, 100, 320, 560, 800)):
        tr.no(a + 16 + i * 8, x, 260, 1.0)
    S.nghi(2.2)
    # cuốn luôn đồng đội
    S.toan(-1200, 3700, push=1)
    for c, d in (("MC", 0), ("VB", 7)):
        q = S[c]
        q.to(S.t + d, S.t + d + 14, "o", y=620), q.to(S.t + d, S.t + d + 40, "l", rot=720), q.to(S.t + 4, S.t + 40, "l", x=(-2300 if c == "VB" else -1750)), q.to(S.t + d + 26, S.t + d + 40, "i", y=0)
        q.tr["rot"].set(S.t + d + 41, 0), q.face(S.t + d, 10)
    S.snd("huyt", 1, 4), S.nghi(.9)
    S.noi("MC", "Spin! Cậu cuốn cả bọn tôi rồi!", 10, cx="hét trong gió", tay=False, nghi=.0)
    S.snd("roi", 1), S.snd("roi", 1, 6), S.cam.shake(S.t, 40, 10), dust(S.fx, S.t, -1750), dust(S.fx, S.t + 6, -2300)
    CC.to(S.t, S.t + 20, spin=2), S.nghi(.3)
    S.can("CC", 1300, push=1)
    S.noi("CC", "Đấy gọi là… chiến thuật!", 2, cx="gượng gạo", tay=False)
    # Smash: cầu nổ
    S.toan(-2300, 3300, push=1)
    ph.to(S.t - 20, S.t + 10, x=-3300), VB.set(S.t, "v_guard", x=-1850, F=-1, y=0, rot=0).face(S.t, 6), MC.set(S.t, "stand", x=-1250, F=1).face(S.t, 6)
    S.ghi("chieu", "CẦU LÔNG CÔNG PHÁ", 2.4, dt=2, ai="SMASH", color="ffb14a")
    for i, (tx, dly) in enumerate(((-2700, 0), (-3150, 20), (-3600, 40))):
        b = S.t + 4 + dly
        VB.to(b, b + 6, "o", "v_wind").to(b + 7, b + 10, "o", "v_smash"), S.snd("vut", 1, 4 + dly + 7), S.snd("dap", 1, 4 + dly + 9)
        S.sau.append(lambda b=b, tx=tx: dap_cau(S, VB, b, tx, 1300, 8))
        explosion(S.fx, b + 17, tx, 1280, 360, CAM, 26, seed=i + 2), S.snd("no", 1.1, 4 + dly + 17), S.cam.shake(b + 17, 60, 14), ph.no(b + 18, tx, 520, 1.2), kb.no(b + 18, tx, 420, 1.1)
    S.nghi(3.6), S.dang("VB", "v_guard", 8)
    S.toan(-2300, 2700, push=1), kb.set(S.t, x=-3000, F=1, nhun=.4)
    S.dang("VB", "cui", 8, bc=2)
    S.noi("VB", "Con sóc này… trông béo tốt ghê.", 2, cx="thèm thuồng", tay=False)
    S.can("CH", 640)
    S.noi("CH", "Này! Cấm ăn kỵ binh của ta!", 7, cx="hốt hoảng", tay=False)
    S.dang("VB", "v_guard", 6)
    # Mochi: lao và không phanh kịp
    S.ghi("chieu", "PINK RUSH", 2.0, dt=2, ai="MOCHI", color="ff9fcb")
    S.toan(300, 3900, push=1)
    tr.to(S.t - 30, S.t, x=900), tr.set(S.t, nhun=1.2)
    S.dang("MC", "dash", 4)
    b = S.t + 6
    MC.to(b, b + 26, "i", x=2700), pink_streak(S.fx, b, b + 28, MC), MC.run(b, b + 30, 7, 48), S.snd("vut", 1.2, 6), S.snd("bay", 1, 8)
    for i in range(8):
        tr.no(b + 13 + int(i * 1.8), -300 + i * 380, 260, 1.15)
    burst(S.fx, b + 18, 500, 1100, 190, HONG), burst(S.fx, b + 22, 1300, 1100, 190, HONG), S.snd("dam", 1, 24), S.snd("dam", 1, 28)
    S.nghi(1.1)
    S.toan(2650, 2600, push=1)
    S.noi("MC", "Phanh! Phanh! Phanh ở đâu!", 7, cx="hoảng hốt", tay=False, nghi=0)
    MC.set(S.t - 30, "dash", x=1300, F=1), MC.to(S.t - 30, S.t, "l", x=2880), MC.run(S.t - 30, S.t, 6, 50)
    S.no(3080, 900, 260), S.snd("dam", 1.5), S.snd("cot", 1.2), S.cam.shake(S.t, 80, 16), S.dang("MC", "hit", 3, bc=10), MC.to(S.t, S.t + 8, "o", x=2700), dizzy(S.fx, S.t + 4, S.t + 40, lambda f: (MC.pos(f, "head")[0], MC.pos(f, "head")[1] - 240), 170)
    DC.la_roi(S.fx, S.t + 2, S.t + 40, S.rect, 22), S.nghi(1.5)
    # chỉ huy xông trận
    S.toan(650, 3500, push=1)
    MB.set(S.t, x=2500, di=1.6, F=-1).to(S.t, S.t + 46, "l", x=1150), S.snd("meo", 1.2, 4)
    S.dat("CC", -300, 1, 6, "guard"), S.dat("VB", -880, 1, 6, "v_guard"), MC.set(S.t, "stand", x=250, F=1).face(S.t, 6)
    S.noi("CC", "Đội hình tam giác! Tam giác!", 6, cx="hét lệnh", tay=False)
    S.noi("MC", "Tam giác là cái gì?", 6, cx="hét lại", tay=False)
    S.noi("VB", "Là bánh kẹp!", 2, cx="hồ hởi", tay=False)
    S.noi("CH", "Vì gia đình! Tiến lên!", 6, cx="hét, quyết liệt", tay=False, nghi=.15)
    t1 = S.t
    MB.to(t1, t1 + 14, "l", x=820), MC.to(t1, t1 + 8, "i", "dash", x=420).to(t1 + 8, t1 + 11, "o", "punch", x=470)
    S.nghi(.5)
    speed_lines(S.fx, S.t, S.t + 10, S.rect), flash(S.fx, S.t, 5, S.rect), S.no(760, 900, 260, 0, pal=HONG), S.snd("dam", 1.5), S.snd("giap_vo", 1.4, 2), S.cam.shake(S.t, 90, 16)
    CH.tr["mu"].set(S.t + 2, 2), CH.face(S.t + 1, 9), MB.to(S.t, S.t + 14, "o", x=1250, rot=8).to(S.t + 16, S.t + 24, rot=0, di=0), S.nghi(1.1)
    S.nhac("im")
    MC.to(S.t, S.t + 10, "io", "stand")
    S.can("CH", 600, push=.88)
    CH.face(S.t, 7), S.snd("coc", .6), S.nghi(.8)
    S.noi("CH", "Mũ… mũ của ta… vỡ rồi…", 4, cx="tủi thân, sắp khóc", tay=False, nghi=.5)
    S.toan(900, 3000, push=1)
    S.noi("CH", "Rút… rút quân!", 5, cx="nghẹn, quay đi", tay=False)
    MB.set(S.t, F=1).to(S.t, S.t + 4, di=1).to(S.t, S.t + 150, "l", x=3600), tr.set(S.t, F=1, nhun=1.4).to(S.t, S.t + 60, "i", x=5500), S.snd("buoc_chuot", 1.2), S.snd("meo", .8, 10)
    kb.set(S.t, F=-1).to(S.t, S.t + 40, "i", x=-7500), ph.set(S.t, F=-1).to(S.t, S.t + 40, "i", x=-7500)
    S.nhac("hai", .8)
    S.mat(8, "MC"), S.nghi(1.6)
    S.toan(-250, 2700)
    S.dang("CC", "cheer", 8, bc=2), S.quay(-1, "MC"), S.quay(1, "VB")
    S.noi("CC", "Thắng rồi! Đúng như kế hoạch của thủ lĩnh thiên tài!", 2, cx="đắc thắng", tay=False)
    S.noi("MC", "Kế hoạch nào?", 6, cx="lạnh lùng")
    S.dang("CC", "stand", 8), S.dang("VB", "stand", 8)
    S.noi("VB", "Cái nắp nồi này… vẫn còn mùi súp.", 2, cx="hít hà sung sướng")
    S.can("MC", 1250), S.quay(1, "MC"), S.mat(4, "MC")
    S.noi("MC", "Mà này… hình như nó khóc. Hai người có thấy không?", 4, cx="áy náy")
    DC.dau_chan(S.fx, S.t, S.t + 260, [500 + i * 150 for i in range(15)], 1352)
    S.toan(900, 2900, push=(1300, 2600)), S.snd("lap_lanh", .9)
    S.noi("CC", "Nhìn kìa! Dấu chân thằng bé!", 7, cx="phát hiện")
    for i, c in enumerate(("CC", "MC", "VB")):
        S.di(c, S[c].tr["x"].at(S.t) + 2300, 17, chay=True, dt=i * 4)
    S.noi("MC", "Mau lên, trước khi mất dấu!", 6, cx="gấp", tay=False)
    S.nghi(.9), DC.den(S.fx, S.t - 14, S.t + 6, S.rect, 14, 0), S.nghi(.25)
    return S


# ============================================================================================== 5
def c05():
    S = Canh("C05", "lau_dai", ("CH", "TO", "CC", "MC", "VB", "T1", "T2"), mau="dem")
    CC, MC, VB, TO, CH = (S[c] for c in ("CC", "MC", "VB", "TO", "CH"))
    S.an("TO", "CH", "T1", "T2")
    S.dat("CC", -900, 1, 8), S.dat("MC", -1400, 1, 8), S.dat("VB", -1950, 1, 1)
    DC.den(S.fx, 1, 20, S.rect, 0, 18), S.nhac("bi_an")
    ts = S.t
    DC.suong(S.fx, ts, ts + 760, S.rect, .22, n=9)
    S.toan(300, 3900, foot=.07, push=(200, 3500))
    for c in ("CC", "MC", "VB"):
        S.di(c, S[c].tr["x"].at(1) + 750, 8)
    S.nghi(.6)
    S.dan("Sau màn sương là một tòa lâu đài cổ. Đổ nát. Phủ đầy dây leo. Và im lìm như thể đã bị cả thế giới bỏ quên.", cx="trầm, huyền bí")
    S.doi("CC", "MC", "VB", w=2500)
    S.quay(-1, "CC")
    S.noi("CC", "Được rồi. Smash, cậu vào trước đi.", 8, cx="run", tay=False)
    S.noi("VB", "Sao lại là tôi?", 1)
    S.noi("CC", "Vì thủ lĩnh thì phải… chỉ huy từ phía sau.", 2, cx="lấp liếm")
    S.noi("MC", "Tránh ra, để tôi.", 6, cx="bực mình", nghi=.1)
    S.toan(300, 2700, push=(500, 2300))
    S.di("MC", 420, 15), S.quay(1, "CC", dt=10), S.nghi(1.9)
    S.nhac("im"), S.snd("cua", 1.6), S.nghi(.8)
    DC.anh_cua(S.fx, S.t, S.t + 40, S.rect), S.snd("lap_lanh", 1.2, 6), S.nghi(1.7)
    # ---- bên trong
    S.mau("ngay"), S.sang("sanh"), S.nhac("ky_dieu")
    ti = S.t
    S.fx.items = [(a, ti - 1 if z == ts + 760 else z, w, fn) for a, z, w, fn in S.fx.items]
    flash(S.fx, ti, 16, S.rect, "#ffffff", 2)
    DC.ngua_go(S.fx, ti, ti + 2400)
    kem = Dam(S, ["L5"], 7, 3600, 21, (1300, 1410), 1, -900)
    kem.set(1, vis=0), kem.set(ti, vis=1, nhun=.8, x=-2300).to(ti, ti + 700, "l", x=500)
    tre = Dam(S, ["T1", "T2", "T3", "T2"], 6, 1500, 22, (1290, 1330), 1, -2000, sc=.8)
    tre.set(1, vis=0), tre.set(ti, vis=1, nhun=.9)
    S.dat("CC", -3300, 1, 7), S.dat("MC", -3750, 1, 7), S.dat("VB", -4300, 1, 7)
    S.dat("T1", -300, -1, 2), S.dat("T2", 150, -1, 2)
    S.snd("tre_cuoi", 1), S.snd("tre_cuoi", .8, 70)
    S.toan(-2400, 3300, push=(300, 3500)), S.nghi(5.2)
    S.dat("CC", -1250, 1, 7), S.dat("MC", -1700, 1, 7), S.dat("VB", -2200, 1, 7)
    S.toan(-1650, 2700)
    S.noi("VB", "Kẹo. Bánh. Kem. Đùi gà. Tôi… chết rồi à?", 5, cx="rưng rưng hạnh phúc", tay=False)
    S.noi("CC", "Nếu là mơ… thì cấm ai gọi ta dậy.", 7, cx="ngây ngất", tay=False)
    S.di("T1", -760, 9), S.di("T2", -420, 9)
    S.toan(-1200, 2800), S.nghi(.8)
    S.noi("T1", "Em chào anh chị! Anh chị chơi ngựa gỗ không ạ?", 2, cx="hồn nhiên")
    S.quay(1, "MC")
    S.noi("MC", "Các em… không bị nhốt ở đây à?", 7, cx="ngạc nhiên, dịu dàng")
    S.noi("T2", "Nhốt gì ạ? Ở đây ngày nào cũng có bánh kem mà!", 2, cx="cười khanh khách")
    S.noi("MC", "Thế ai đưa các em đến đây?", 1, cx="dịu dàng")
    S.doi("T1", "T2", w=1500)
    S.noi("T1", "Em nghe thấy tiếng sáo trong mơ. Hay ơi là hay! Mở mắt ra là thấy ngựa gỗ rồi.", 2, cx="mơ màng kể")
    S.doi("MC", "T1", w=1900)
    S.noi("MC", "Các em không nhớ nhà sao?", 8, cx="lo lắng")
    S.mat(4, "T1", "T2")
    S.noi("T2", "Có ạ. Nhưng bác Sáo bảo, bố mẹ bận lắm, chưa đến đón được.", 4, cx="xịu xuống")
    S.can("VB", 1200), S.snd("nhai", 1.2), VB.osc("hd", S.t, S.t + 34, 5, 7), S.mat(2, "VB"), S.nghi(1.3)
    S.noi("VB", "Tôi xin tuyên bố… vụ án đã phá xong. Mình ở lại đây luôn đi.", 2, cx="miệng đầy bánh, mãn nguyện", tay=False)
    S.toan(-1200, 2800)
    S.noi("CC", "Nhổ ra! Biết đâu có độc!", 6, cx="hốt hoảng")
    S.noi("VB", "Độc mà ngon thế này… thì tôi chịu.", 3, cx="nhắm mắt thưởng thức")
    # góc đại sảnh
    S.nhac("am_ap")
    for d in (tre,):
        d.set(S.t, x=-2100)
    S.dat("CH", 1010, -1, 5), CH.tr["mu"].set(S.t, 4), S.dang("CH", None, 1, a=(30, 0), b=(60, 0), hd=18)
    mt = S.t
    ong = [True]
    S.fx.add(mt, mt + 1500, lambda p, u, f: DC.mu_giap(p, CH.pos(f, "hip")[0] - 62, 1330, .52, f >= S.va) if f < S.va + 22 else None, "fr")
    S.va = 10 ** 9
    S.toan(1010, 1100, foot=.16, push=.85)
    S.nghi(.4)
    S.dan("Trong một góc đại sảnh, có kẻ đang không vui chút nào.", cx="nhẹ nhàng")
    S.snd("sut_sit", 1), S.nghi(.6)
    S.dat("TO", 250, 1, 1), S.di("TO", 700, 8)
    S.toan(860, 1700, push=.95), S.nghi(1.6)
    S.dang("TO", "quy", 9, bc=8)
    S.noi("TO", "Mũ của cậu hỏng rồi à? Để tớ sửa cho.", 3, cx="hiền lành", tay=False)
    S.can("CH", 640), S.mat(8, "CH")
    S.noi("CH", "Không ai sửa được đâu. Nó vỡ rồi.", 4, cx="sụt sịt", tay=False)
    S.toan(860, 1500, push=.94)
    S.noi("TO", "Được mà! Mẹ tớ là thợ may đấy. Miếng này xanh, miếng này vàng… miếng này là túi áo tớ.", 2, cx="chăm chú, líu lo", tay=False)
    S["TO"].osc("aL", S.t - 90, S.t + 40, 16, 7), S["TO"].osc("bL", S.t - 90, S.t + 40, 16, 8), S.snd("may_va", 1, -60), S.nghi(1.0)
    S.va = S.t
    S.snd("lap_lanh", 1.2), S.nghi(.6)
    S.noi("TO", "Xong! Giờ nó còn đẹp hơn trước.", 2, cx="tự hào", tay=False)
    S.va = S.t - 20
    CH.tr["mu"].set(S.t + 3, 3), S.dang("CH", "stand", 8, bc=7), S.nghi(.6)
    S.can("CH", 620)
    S.noi("CH", "Sao cậu… lại tốt với tớ? Tớ là chuột mà.", 8, cx="ngập ngừng", tay=False)
    S.can("TO", 1000)
    S.noi("TO", "Thì sao? Cậu là bạn tớ.", 2, cx="tỉnh bơ, ấm áp", tay=False)
    S.toan(840, 1300, push=.86), CH.face(S.t, 5), S.di("CH", 850, 8), S.nghi(1.0), CH.face(S.t, 2), S.dang("CH", None, 8, a=(200, 0), b=(-20, 0)), S.snd("lap_lanh", .7), S.nghi(1.0)
    S.noi("CH", "Bạn… Lâu lắm rồi, không ai gọi tớ như thế.", 3, cx="nghèn nghẹn", tay=False)
    S.noi("TO", "Thế mai mình chơi trốn tìm nhé!", 2, cx="hớn hở", tay=False)
    S.can("CH", 640), S.mat(4, "CH"), S.nghi(.9)
    S.noi("CH", "Ừ. Mai nhé.", 4, cx="buồn, gượng cười", tay=False, nghi=.9)
    # nhận ra Tôm
    S.toan(100, 3100)
    S.an("T1", "T2")
    S.dat("CC", -250, 1, 7), S.dat("MC", -750, 1, 7), S.dat("VB", -1300, 1, 2)
    S.noi("MC", "Tóc đỏ rối, áo ngủ sọc xanh… Là Tôm! Tìm thấy rồi!", 7, cx="reo khẽ")
    S.di("CC", 150, 10), S.dang("TO", "stand", 8, bc=7), S.quay(-1, "TO", "CH", dt=8)
    S.noi("CC", "Tôm ơi! Mẹ cháu nhờ bọn chú đến đón. Về nhà thôi!", 2, cx="vui vẻ")
    S.can("TO", 1000, push=1)
    S.noi("TO", "Về nhà ạ? Nhưng mà…", 8, cx="ngập ngừng", tay=False, nghi=.2)
    S.nhac("im"), S.snd("cau_sao", 1.3), DC.not_nhac(S.fx, S.t, S.t + 70, lambda f: (1500, 300), -1, 6)
    S.toan(300, 3300, push=(700, 3000))
    for c in ("CC", "MC", "VB", "TO"):
        S.mat(7, c, dt=10), S.quay(1, c, dt=12)
    S.nghi(3.2)
    return S


# ============================================================================================== 6
def c06():
    S = Canh("C06", "sanh", ("T1", "TO", "T2", "CC", "MC", "VB", "TS", "T3"))
    CC, MC, VB, TS = (S[c] for c in ("CC", "MC", "VB", "TS"))
    S.dat("CC", -500, 1, 7), S.dat("MC", -950, 1, 7), S.dat("VB", -1480, 1, 7)
    S.dat("TO", 350, 1, 2), S.dat("T1", 60, 1, 2), S.dat("T2", 640, 1, 2), S.dat("T3", -200, 1, 2)
    S.dat("TS", 2480, -1, 1, "thoi", y=715, sao=1)
    DC.ngua_go(S.fx, 1, 3000)
    S.nhac("sao_am")
    S.toan(2250, 2750, cy=45, push=(2300, 2450, -45)), TS.tr["bong"].set(1, 0)
    DC.not_nhac(S.fx, 1, 110, S.P("TS", "head", 330, 90), -1, 7)
    S.nghi(1.2)
    S.dan("Từ trên cầu thang, một người đàn ông chậm rãi bước xuống. Trên tay là một cây sáo cũ kỹ.", cx="trầm lắng")
    t0 = S.t
    S.dang("TS", "stand", 10), TS.tr["sao"].set(S.t + 4, 0)
    TS.to(t0 + 8, t0 + 30, "l", x=2320).to(t0 + 30, t0 + 118, "l", x=1160), TS.to(t0 + 30, t0 + 118, "l", y=0), TS.run(t0 + 8, t0 + 118, 24, 22)
    S.toan(1500, 3900, cy=330, push=(900, 3500, Canh_cy(3500))), TS.tr["bong"].set(t0 + 118, 1)
    S.nghi(3.2)
    S.noi("T1", "Bác Sáo! Bác Sáo xuống rồi!", 2, cx="reo vui", tay=False, nghi=.1)
    S.snd("tre_cuoi", 1)
    for i, (c, x) in enumerate((("T1", 610), ("TO", 360), ("T2", 860), ("T3", 110))):
        S.di(c, x, 13, chay=True, dt=i * 3)
    S.nghi(1.6)
    S.toan(-50, 3700, push=1)
    S.dang("CC", "guard", 6, bc=6), S.dang("VB", "v_guard", 6, bc=6), S.dang("MC", None, 6, bc=6, lean=8, b=(10, 0))
    S.noi("CC", "Đứng lại! Tránh xa bọn trẻ ra!", 6, cx="cương quyết", tay=False)
    S.snd("trong", 1)
    for i, c in enumerate(("T1", "TO", "T2", "T3")):
        S.quay(-1, c, dt=i * 3), S.dang(c, "che", 7, 2 + i * 3, bc=6)
    S.nghi(.7)
    S.doi("T1", "TO", "T2", w=1900)
    S.noi("T2", "Không được đánh bác ấy!", 6, cx="bướng bỉnh", tay=False)
    S.noi("T1", "Bác ấy nấu cháo cho chúng em. Kể chuyện cho chúng em ngủ. Bác ấy tốt lắm!", 6, cx="bênh vực", tay=False)
    S.noi("TO", "Bác ấy còn dạy cháu thổi sáo nữa!", 6, cx="hăng hái bênh", tay=False)
    S.doi("CC", "MC", "VB", w=2300)
    S.mat(7, "CC", "MC", "VB"), S.dang("CC", "stand", 10), S.dang("VB", "stand", 10), S.dang("MC", "stand", 10)
    S.noi("VB", "Ơ… thế ai mới là người xấu?", 1, cx="gãi đầu", tay=True)
    S.noi("MC", "Khoan đã. Bọn trẻ thật sự quý ông ấy. Có gì đó không đúng.", 8, cx="hạ giọng, phân vân")
    S.can("TS", 1250)
    S.mat(3, "TS")
    S.noi("TS", "Đừng sợ, các con. Khách đường xa đến chơi thôi mà. Mời ngồi, bánh còn nóng.", 3, cx="ấm áp, điềm đạm")
    S.toan(0, 3300)
    for c in ("T1", "TO", "T2", "T3"):
        S.dang(c, "stand", 8, bc=2)
    S.di("VB", -1000, 12), S.mat(2, "VB"), S.nghi(.6), S.snd("truot", .6), S.dang("MC", None, 5, a=(190, 0)), VB.to(S.t, S.t + 6, "o", x=-1450), S.mat(4, "VB"), S.nghi(.5), S.dang("MC", "stand", 6)
    S.doi("CC", "TS", w=2700)
    S.noi("CC", "Cảm ơn bác. Nhưng dân làng treo thưởng tận ba trăm đồng vàng để tìm bọn trẻ. Nên chúng tôi…", 2, cx="xởi lởi", nghi=.1)
    S.nhac("im"), S.snd("tram", 1)
    S.can("TS", 1050, push=.8), S.mat(1, "TS"), S.nghi(.9)
    S.noi("TS", "Dân làng… treo thưởng?", 6, cx="lạnh hẳn đi, nói chậm", tay=False, nghi=.5)
    S.nhac("hac_am"), S.mau("toi")
    S.noi("TS", "Họ lại hứa trả tiền cơ à. Họ hứa… giỏi lắm.", 6, cx="cười khẩy, cay đắng", tay=False)
    S.toan(100, 3300, push=(400, 2700))
    S.mat(8, "CC", "MC", "VB"), S.mat(8, "T1", "TO", "T2", "T3")
    S.noi("MC", "Bác… biết họ sao?", 8, cx="dè dặt")
    S.noi("TS", "Biết chứ. Ta biết họ rõ hơn bất kỳ ai.", 6, cx="chậm, nén giận")
    S.can("TS", 900, push=.85)
    S.noi("TS", "Không đứa trẻ nào về làng đó cả. Không một đứa nào!", 6, cx="dằn từng chữ, giận dữ", tay=False)
    S.toan(0, 3700, push=1)
    S.dang("TS", "raise", 5)
    for i in range(3):
        S.snd("sap_cua", 1.3, i * 9), S.cam.shake(S.t + i * 9, 70, 8), flash(S.fx, S.t + i * 9, 4, S.rect, "#2a1a4a")
    for c in ("CC", "MC", "VB"):
        S.nhay(c, 80, 10), S.mat(7, c)
    S.nghi(1.8)
    return S


def Canh_cy(w, foot=.09):
    return G + foot * w * .5625 - w * .28125


# ============================================================================================== 7
def c07():
    S = Canh("C07", "sanh", ("CC", "MC", "VB", "TS", "T1", "TO", "T2"), mau="toi")
    CC, MC, VB, TS = (S[c] for c in ("CC", "MC", "VB", "TS"))
    S.dat("CC", -800, 1, 6, "guard"), S.dat("MC", -1300, 1, 6), S.dat("VB", -1780, 1, 6, "v_guard")
    S.dat("TS", 1000, -1, 6), S.dat("T1", 1500, -1, 8), S.dat("TO", 1800, -1, 8), S.dat("T2", 2100, -1, 8)
    S.nhac("tran_sao")
    S.toan(100, 3600, push=(0, 3300))
    S.noi("TS", "Các con, lùi lại phía sau ta.", 6, cx="trầm, dứt khoát")
    for i, c in enumerate(("T1", "TO", "T2")):
        S.di(c, 2700 + i * 260, 13, chay=True)
    S.dang("TS", "thoi", 7), TS.tr["sao"].set(S.t + 5, 1), S.nghi(.6)
    S.nhanh(S.t, S.t + 10 ** 6)
    # sóng xung kích
    S.toan(-300, 3700, push=1)
    S.snd("cau_sao", 1.2), DC.not_nhac(S.fx, S.t, S.t + 50, S.P("TS", "head", 330, 90), -1, 6), S.nghi(.6)
    DC.song_am(S.fx, S.t, 700, 700, -1, 2900, 18), S.snd("song", 1.4), S.cam.shake(S.t + 4, 70, 16)
    for i, c in enumerate(("CC", "MC", "VB")):
        a = S[c]
        d = 7 + i * 3
        a.to(S.t + d, S.t + d + 4, "o", "hit").face(S.t + d, 9), a.to(S.t + d, S.t + d + 18, "o", x=a.tr["x"].at(S.t) - 260)
    S.nghi(1.2)
    S.dang("CC", "guard", 10, bc=8), S.dang("VB", "v_guard", 10, bc=8), S.dang("MC", "stand", 10, bc=8)
    S.toan(-1550, 2800)
    S.noi("VB", "Nhạc kiểu gì mà nghe… đau cả răng!", 9, cx="nhăn nhó")
    S.can("MC", 1250)
    S.mat(6, "MC")
    S.noi("MC", "Khoan. Nghe kỹ đi! Mỗi lần đổi giai điệu, ông ấy phải lấy hơi. Đó là khoảng trống!", 6, cx="nhanh, sắc sảo")
    S.toan(-1550, 2800)
    S.noi("MC", "Spin phá hơi! Smash ép từ xa! Tôi áp sát!", 6, cx="ra lệnh")
    S.noi("CC", "Lần đầu tiên ta được nghe một kế hoạch thật!", 7, cx="cảm động")
    S.noi("VB", "Nghe hay đấy. Xong việc có được ăn không?", 1, cx="tỉnh bơ")
    S.noi("MC", "Có! Ăn gì cũng được! Đánh đi!", 6, cx="gào lên")
    S.can("VB", 1100, push=.85), S.mat(6, "VB"), S.dang("VB", "v_guard", 5), S.snd("trong", 1)
    S.noi("VB", "Vậy thì… tôi nghiêm túc đây.", 6, cx="trầm hẳn xuống", tay=False)
    # phối hợp
    S.toan(-420, 4000, push=1)
    S.nhac("tran")
    CC.to(S.t, S.t + 8, spin=16), S.dang("CC", "palm", 6, bc=6), prop_blur(S.fx, CC, S.t, S.t + 150), S.snd("loc", 1), S.dang("TS", None, 5, 12, bc=7, lean=-8)
    DC.loc(S.fx, S.t + 6, S.t + 80, (lambda a: lambda f: -800 + 1550 * min(1, (f - a) / 30))(S.t + 6), 1200, 330)
    t0 = S.t + 26
    DC.khien(S.fx, t0, t0 + 70, S.P("TS", "chest", 0, 60), 430, hits=[(t0 + 14, 640, 520), (t0 + 28, 640, 800), (t0 + 42, 660, 620)])
    S.snd("khien", 1, 26), S.dang("TS", None, 5, 24, lean=2, bc=6)
    for i, (dly, ty) in enumerate(((20, 520), (34, 800), (48, 620))):
        b = S.t + dly
        VB.to(b, b + 6, "o", "v_wind").to(b + 7, b + 10, "o", "v_smash").face(b, 6), S.snd("dap", 1, dly + 9), S.snd("bung", 1, dly + 20)
        S.sau.append(lambda b=b, ty=ty: dap_cau(S, VB, b, 650, ty, 11, 260))
        burst(S.fx, b + 20, 640, ty, 150, CAM)
    S.nghi(3.9)
    S.can("TS", 1100, push=1), TS.tr["sao"].set(S.t, 0), S.dang("TS", "stand", 4, bc=8), S.snd("tho", 1.3), S.nghi(.55)
    S.can("MC", 1100, push=1), S.mat(6, "MC")
    S.noi("MC", "Bây giờ!", 6, cx="quát", tay=False, nghi=.05)
    S.toan(100, 3500, push=1)
    b = S.t
    S.dang("MC", "dash", 3), MC.to(b + 2, b + 13, "i", x=560), pink_streak(S.fx, b + 2, b + 16, MC), MC.run(b, b + 13, 7, 48), MC.to(b + 12, b + 15, "o", "punch"), S.snd("vut", 1.2, 2)
    burst(S.fx, b + 14, 860, 760, 260, HONG), S.snd("dam", 1.5, 14), S.cam.shake(b + 14, 80, 14), TS.to(b + 14, b + 18, "o", "hit").face(b + 14, 9), TS.to(b + 14, b + 30, "o", x=1420)
    speed_lines(S.fx, b + 12, b + 22, S.rect), S.nghi(1.7)
    S.doi("CC", "VB", w=2300, push=1), S.dang("CC", "cheer", 6, bc=2), S.nhay("CC", 120)
    S.noi("CC", "Trúng rồi!", 2, cx="reo", tay=False)
    S.can("TO", 1100), S.mat(5, "TO")
    S.noi("TO", "Đừng đánh nhau nữa mà!", 5, cx="mếu máo", tay=False)
    # người thổi sáo nghiêm túc
    S.nhac("hac_am")
    S.can("TS", 950, push=.85), S.dang("TS", "stand", 10, bc=6)
    S.noi("TS", "Khá lắm. Nhưng ta đã thổi khúc này… từ trước khi các ngươi biết đi.", 6, cx="khàn, bình thản đáng sợ", tay=False)
    S.toan(-420, 4000, push=1)
    S.dang("TS", "thoi", 6), TS.tr["sao"].set(S.t + 4, 1), S.dang("CC", "guard", 6, bc=8), S.dang("VB", "v_guard", 6, bc=8), S.dang("MC", None, 6, bc=8, lean=6)
    DC.vong_phep(S.fx, S.t, S.t + 230, 1300, 1362, 620), DC.not_nhac(S.fx, S.t, S.t + 230, S.P("TS", "head", 330, 90), -1, 12, dai=2600, len_=420), S.snd("cau_sao_toi", 1.4), S.nghi(1.3)
    # Smash: cầu bị trả lại
    b = S.t
    VB.to(b, b + 6, "o", "v_wind").to(b + 7, b + 10, "o", "v_smash"), S.snd("dap", 1, 9)
    S.sau.append(lambda b=b: tra_cau(S, VB, b))
    S.snd("vector", 1, 22), VB.face(b + 24, 7)
    explosion(S.fx, b + 36, float(VB.tr["x"].at(b)), 800, 420, CAM, 26), S.snd("no", 1.2, 36), S.cam.shake(b + 36, 80, 14), VB.to(b + 36, b + 44, "o", "fall", y=160).face(b + 36, 9), VB.to(b + 46, b + 54, "i", "ko", y=0).face(b + 52, 10), VB.to(b + 36, b + 54, "o", x=VB.tr["x"].at(b) - 250), S.snd("roi", 1, 54)
    S.nghi(2.4)
    # Spin: lốc đảo chiều
    b = S.t
    CC.to(b, b + 5, "o", "palm", spin=16).face(b, 6), DC.loc(S.fx, b + 2, b + 46, lambda f, b=b: (-700 + 900 * min(1, (f - b) / 14) - 1000 * max(0, (f - b - 16) / 14)), 1250, 360), S.snd("loc", 1.1), S.snd("song", 1, 15)
    CC.face(b + 18, 7), CC.to(b + 24, b + 36, "o", y=700), CC.to(b + 24, b + 48, "l", rot=-630).face(b + 25, 10), CC.to(b + 37, b + 48, "i", y=0), CC.set(b + 49, "ko", spin=.5), S.snd("roi", 1.3, 49), S.cam.shake(b + 49, 70, 12), dust(S.fx, b + 49, float(CC.tr["x"].at(b)))
    S.nghi(2.4)
    # Mochi: bị giai điệu giữ lại
    b = S.t
    S.toan(300, 3100, push=(500, 2600))
    MC.set(b, "dash", x=-900).face(b, 6), MC.to(b, b + 14, "i", x=420), pink_streak(S.fx, b, b + 14, MC), S.snd("vut", 1.1)
    MC.to(b + 14, b + 22, "o", "air", y=330).face(b + 15, 7), S.snd("cau_sao_toi", 1.2, 12)
    for k in range(4):
        S.fx.add(b + 14, b + 62, lambda p, u, f, k=k: (lambda q: p.line(ell(q[0], q[1] - 150 + k * 110, 270, 50, 12 * math.sin(f / 5 + k), 30), 14, DC.SAO[k % 2], .85, True))(MC.pos(f, "hip")), "fr")
    MC.jitter(b + 22, b + 60, 5), S.nghi(1.2)
    S.noi("MC", "Không… cử động… được…", 8, cx="gồng mình", tay=False, nghi=.15)
    e = S.t
    S.fx.items = [(a, e if (a == b + 14 and z == b + 62) else z, w, fn) for a, z, w, fn in S.fx.items]
    MC.jit_[-1] = (b + 22, e, 5)
    MC.to(e, e + 12, "l", "fall", x=-600).face(e, 9), MC.to(e + 4, e + 14, "i", y=0), MC.to(e + 14, e + 18, "o", "ko").face(e + 14, 10), S.snd("roi", 1.3, 14), S.cam.shake(e + 14, 60, 12), dust(S.fx, e + 14, -600)
    S.toan(-300, 3500, push=1), S.nghi(1.6)
    S.nhanh_[-1] = (S.nhanh_[-1][0], S.t)
    S.nhac("hac_am")
    S.toan(-1300, 2900)
    S.noi("CC", "Thủ lĩnh… đề nghị… nghỉ giải lao…", 10, cx="thều thào", tay=False)
    S.toan(600, 3000, push=(300, 2700))
    S.dang("TS", "stand", 8, bc=1), TS.tr["sao"].set(S.t, 0), S.di("TS", 500, 8), S.nghi(1.3)
    S.noi("TS", "Đến giờ rồi. Các con, lại đây.", 1, cx="mệt mỏi, nhẹ như ru", tay=False)
    MC.to(S.t, S.t + 10, "io", rot=-60)
    S.toan(-300, 2300)
    S.noi("MC", "Ông định… làm gì bọn trẻ?", 4, cx="yếu ớt", tay=False)
    S.can("TS", 950, push=.86)
    S.noi("TS", "Lấy lại… những gì họ đã lấy của ta.", 4, cx="đau đớn, trầm", tay=False, nghi=.8)
    DC.den(S.fx, S.t - 12, S.t + 14, S.rect, 20, 0), S.nghi(.6)
    return S


# ============================================================================================== 8
def c08():
    S = Canh("C08", "sanh_cu", ("O1", "O3", "O2", "TT", "TL", "D1", "D2", "CC", "MC", "VB"), mau="ky_uc")
    O1, O2, O3, TT = (S[c] for c in ("O1", "O2", "O3", "TT"))
    S.an("TL", "D1", "D2", "CC", "MC", "VB")
    S.dat("TT", 60, -1, 2), S.dat("O1", -420, 1, 2), S.dat("O2", -880, 1, 2), S.dat("O3", 520, -1, 2)
    DC.den(S.fx, 1, 26, S.rect, 0, 24), S.nhac("ky_uc")
    S.toan(-250, 3000, push=(-200, 2600)), S.nghi(.8)
    S.noi("TS", "Nhiều năm trước, ta chỉ là một kẻ hát rong. Đi đến đâu, ta nhặt về những đứa trẻ không ai cần.", cx="kể, hoài niệm, trầm ấm")
    S.dang("TT", "thoi", 8, bc=3), TT.tr["sao"].set(S.t + 4, 1), S.snd("cau_sao_vui", 1), DC.not_nhac(S.fx, S.t, S.t + 130, S.P("TT", "head", 330, 90), -1, 6, VANG)
    for i, c in enumerate(("O1", "O2", "O3")):
        for k in range(4):
            S.nhay(c, 90, 12, 6 + i * 5 + k * 26)
    S.noi("TS", "Chúng ta nghèo lắm. Nhưng đêm nào lâu đài này cũng có tiếng cười.", cx="mỉm cười")
    S.snd("tre_cuoi", .9), S.nghi(1.6)
    S.dang("TT", "stand", 8), TT.tr["sao"].set(S.t, 0)
    S.noi("TT", "Nào, hôm nay nhà mình có súp khoai! Ai ăn hết bát thì được nghe kể chuyện.", 2, cx="vui, ấm áp")
    S.doi("O1", "TT", w=1900)
    S.noi("O1", "Bác ơi, lớn lên con sẽ làm đại tướng! Con sẽ bảo vệ cả nhà mình!", 2, cx="hào hứng, bé trai", tay=False)
    S.dang("O1", "cheer", 6, -20), S.dang("O1", "stand", 8, 14)
    S.noi("TT", "Vâng, thưa đại tướng.", 3, cx="trìu mến")
    # mùa đông
    DC.den(S.fx, S.t - 6, S.t + 12, S.rect, 6, 12)
    S.sang("sanh_dong"), S.mau("dong"), S.nhac("buon")
    for c, x in (("O2", -3000), ("O3", -2250), ("O1", -1500)):
        S.dat(c, x + 420, 1, 4, "nam", y=205), S[c].tr["bong"].set(S.t, 0)
    S.dat("TT", -1080, -1, 4, "quy")
    S.toan(-2100, 3000, push=(-1800, 2600)), S.snd("gio", 1.2), S.nghi(.6)
    S.noi("TS", "Rồi mùa đông năm ấy, bệnh dịch đến. Từng đứa, từng đứa một… ngã xuống.", cx="nghẹn lại")
    S.noi("TS", "Ta bán hết mọi thứ. Áo khoác, giày, cả chiếc nhẫn của mẹ ta. Vẫn không đủ một thang thuốc.", cx="cay đắng")
    S.toan(-1300, 1900, foot=.12, push=.92)
    S.noi("O1", "Bác ơi… con lạnh quá…", 4, cx="yếu ớt, thì thào", tay=False)
    S.noi("TT", "Ráng lên con. Bác sẽ kiếm được thuốc. Bác hứa.", 4, cx="run run, cố vững vàng", tay=False)
    # làng treo thưởng diệt chuột
    DC.den(S.fx, S.t - 6, S.t + 10, S.rect, 6, 10)
    S.an("O1", "O2", "O3"), S.sang("lang_dong"), DC.tuyet(S.fx, S.t, S.t + 1150, S.rect)
    tl = S.t
    S.dat("TL", 420, -1, 2), S.dat("D1", 1000, -1, 8), S.dat("D2", 1450, -1, 8), S.dat("TT", -420, 1, 1)
    ch = Dam(S, ["L4"], 26, 3600, 31, (1300, 1420), 1, 300)
    ch.set(1, vis=0), ch.set(S.t, vis=1, nhun=1)
    S.toan(300, 3500), S.snd("chit", 1), S.nghi(.4)
    S.noi("TS", "Đúng lúc đó, một ngôi làng bị nạn chuột hoành hành. Họ hứa trả thật nhiều tiền.", cx="kể")
    S.can("TL", 1150)
    S.noi("TL", "Đuổi hết lũ chuột đi, bao nhiêu tiền làng cũng trả!", 2, cx="hứa hẹn ngọt ngào")
    S.toan(-300, 3500, push=(-900, 3500))
    S.dang("TT", "thoi", 7), TT.tr["sao"].set(S.t + 4, 1), S.snd("cau_sao", 1.2), DC.not_nhac(S.fx, S.t, S.t + 150, S.P("TT", "head", 330, 90), 1, 7)
    S.quay(-1, "TT", dt=20), TT.to(S.t + 20, S.t + 150, "l", x=-2600), TT.run(S.t + 20, S.t + 150, 24, 24)
    ch.set(S.t + 16, F=-1).to(S.t + 20, S.t + 150, "l", x=-2300)
    S.noi("TS", "Ta đã làm được. Cả đàn chuột theo tiếng sáo của ta, rời khỏi làng.", cx="kể"), S.nghi(1.4)
    ch.set(S.t, vis=0)
    # lật lọng
    S.dat("TT", -150, 1, 2), TT.tr["sao"].set(S.t, 0), S.mat(1, "TL", "D1", "D2")
    S.doi("TT", "TL", w=2300)
    S.noi("TT", "Thưa ông, việc xong rồi. Xin ông cho tôi lấy tiền mua thuốc.", 2, cx="mừng rỡ, thở dốc")
    S.can("TL", 1050), S.nhac("im")
    S.noi("TL", "Tiền? Tiền nào nhỉ? Chuột đi rồi, làng đâu cần ông nữa.", 1, cx="lạnh tanh", nghi=.5)
    S.nhac("buon")
    S.toan(250, 2900, push=.9)
    S.dang("TT", "quy", 10, bc=5)
    S.noi("TT", "Tôi xin các người! Lũ trẻ đang chờ tôi! Chúng sắp chết rồi!", 5, cx="van xin, vỡ giọng", tay=False)
    S.quay(1, "TL", dt=4), S.quay(1, "D1", dt=12), S.quay(1, "D2", dt=20), S["TL"].to(S.t + 6, S.t + 90, "l", x=1500), S["TL"].run(S.t + 6, S.t + 90, 22, 24), S["D1"].to(S.t + 14, S.t + 90, "l", x=1900), S["D1"].run(S.t + 14, S.t + 90, 22, 24)
    S.nghi(1.5)
    S.snd("sap_cua", .9), S.nghi(.5), S.snd("sap_cua", .7), S.nghi(.3)
    S.noi("TS", "Không một cánh cửa nào mở ra.", cx="trống rỗng", nghi=.8)
    # trở về
    DC.den(S.fx, S.t - 6, S.t + 14, S.rect, 6, 14)
    S.fx.items = [(a, S.t - 1 if z == tl + 1150 else z, w, fn) for a, z, w, fn in S.fx.items]
    S.sang("sanh_dong")
    S.an("TL", "D1", "D2")
    S.dat("TT", -1080, -1, 5, "quy")
    for c, x in (("O2", -3000), ("O3", -2250), ("O1", -1500)):
        S.dat(c, x + 420, 1, 11, "nam", y=205)
    S.toan(-1700, 2700, push=(-1500, 2300))
    S.noi("TS", "Khi ta về đến nơi, chúng chỉ còn thoi thóp. Và ta… chỉ còn một cây sáo, cùng một đàn chuột khỏe mạnh.", cx="nức nở kìm nén")
    c4 = Dam(S, ["L4"], 9, 2300, 33, (1385, 1425), 1, -1900, deu=True)
    c4.set(1, vis=0), c4.set(S.t, vis=1)
    S.toan(-1950, 3300, push=(-1900, 3000))
    S.dang("TT", "thoi", 10, bc=5), TT.tr["sao"].set(S.t + 6, 1), S.nhac("hoan_doi"), S.nghi(1.0)
    DC.not_nhac(S.fx, S.t, S.t + 190, S.P("TT", "head", 330, 90), -1, 9), DC.vong_phep(S.fx, S.t, S.t + 200, -1900, 1366, 1500)
    for i, (x, y) in enumerate(((-2600, 1050), (-1850, 1050), (-1100, 1050))):
        DC.hon(S.fx, S.t + 40 + i * 26, S.t + 96 + i * 26, (x - 230, 1080), (-2700 + i * 760, 1330)), S.snd("lap_lanh", 1, 40 + i * 26)
    S.noi("TS", "Ta thổi khúc hoán đổi linh hồn. Gửi từng đứa… từng đứa một… vào cơ thể những con chuột.", cx="run rẩy")
    S.nghi(2.2)
    S.toan(-1500, 2300, push=.9)
    S.noi("TS", "Ta giữ được linh hồn của chúng. Nhưng những thân thể bé nhỏ kia… không bao giờ tỉnh lại nữa.", cx="thì thầm, đau xót", nghi=.8)
    TT.to(S.t, S.t + 14, "io", "quy"), TT.tr["sao"].set(S.t, 0)
    S.toan(-1700, 900, foot=.3, push=.88)
    S.noi("O1", "Bác ơi… sao tay con… bé thế này?", cx="ngơ ngác, sợ hãi", im=True, nghi=1.4)
    # trở lại hiện tại
    DC.den(S.fx, S.t - 14, S.t + 14, S.rect, 14, 14)
    c4.set(S.t, vis=0), S.an("O1", "O2", "O3", "TT")
    S.sang("sanh"), S.mau("toi"), S.nhac("im")
    S.dat("CC", -800, 1, 8, "quy"), S.dat("MC", -300, 1, 7), S.dat("VB", -1450, 1, 8)
    S.doi("CC", "MC", "VB", w=2400, push=.9), S.nghi(.6)
    S.noi("MC", "Vậy là… đội quân chuột ấy… chính là lũ trẻ mồ côi năm xưa.", 5, cx="chết lặng", tay=False, nghi=.9)
    return S


# ============================================================================================== 9
def c09():
    S = Canh("C09", "sanh", ("CH", "TO", "C2", "C3", "CC", "MC", "TS", "VB", "T1", "T2"), mau="toi", meo=False)
    CH, TO, TS, C2, C3 = (S[c] for c in ("CH", "TO", "TS", "C2", "C3"))
    S.dat("TS", 620, -1, 4), S.dat("TO", -260, 1, 8), S.dat("CH", -640, 1, 1)
    CH.tr["mu"].set(1, 3)
    S.dat("T1", -1500, 1, 8), S.dat("T2", -1880, 1, 8), S.dat("C2", -1120, 1, 1), S.dat("C3", -1330, 1, 1)
    S.dat("CC", -2620, 1, 8, "quy"), S.dat("MC", -2170, 1, 8), S.dat("VB", -3120, 1, 8)
    linh = Dam(S, ["L1", "L2", "L4"], 22, 2300, 41, (1392, 1428), -1, 2400)
    tay = Dam(S, ["L4"], 22, 2300, 41, (1392, 1428), 1, 300)
    tay.set(1, vis=0)
    S.nhac("hac_am")
    S.toan(100, 3500, push=(0, 3200)), S.nghi(.4)
    S.noi("TS", "Bao năm nay ta tìm cách trả lại hình hài cho chúng. Chỉ có một con đường: hoán đổi thêm một lần nữa.", 4, cx="mệt mỏi, quyết tâm")
    S.can("TS", 1000, push=.88)
    S.noi("TS", "Lần này, bằng chính con cái của những kẻ đã quay lưng.", 6, cx="lạnh lẽo", tay=False)
    S.dang("TS", "thoi", 8), TS.tr["sao"].set(S.t + 5, 1), S.nhac("hoan_doi")
    tv = S.t
    DC.vong_phep(S.fx, tv, tv + 4000, -450, 1362, 900, cap=(lambda f: (TO.pos(f, "hip")[0], 1362, 1000), lambda f: (CH.pos(f, "hip")[0], 1362, 700)))
    DC.not_nhac(S.fx, tv, tv + 200, S.P("TS", "head", 330, 90), -1, 9)
    S.toan(-150, 2900, push=(-350, 2300)), S.snd("cau_sao_toi", 1), S.nghi(2.4)
    S.quay(-1, "TO")
    S.doi("TO", "CH", w=1500)
    S.noi("TO", "Bạn chuột ơi… tớ sợ.", 5, cx="run rẩy, sắp khóc", tay=False)
    S.can("CH", 620, push=.9), S.mat(7, "CH"), S.nghi(.9)
    S.noi("CH", "Là… là cậu sao?", 7, cx="bàng hoàng", tay=False, nghi=.6)
    S.dan("Người được chọn để đổi lấy hình hài cho nó… chính là người bạn đã vá lại chiếc mũ.", cx="lặng, chậm")
    S.nhac("lua_chon")
    # tháo mũ
    S.toan(-600, 1100, foot=.17, push=.86)
    S.dang("CH", None, 14, a=(-50, 0), b=(-60, 0), hd=6), S.mat(4, "CH"), S.nghi(1.1)
    t = S.t
    CH.tr["mu"].set(t, 4)
    S.fx.add(t, t + 26, lambda p, u, f: DC.mu_giap(p, CH.pos(f, "hip")[0] + 60, 1130 + 160 * (1 - (1 - u) ** 2), .52), "fr")
    CH.to(t, t + 20, "io", a=(40, 0), b=(30, 0), hd=20), S.nghi(1.1)
    vt = (CH.tr["x"].at(S.t) + 60, 1290)
    S.can("CH", 600, push=.95, lech=.2), S.nghi(1.4)
    S.toan(-560, 1200, foot=.17, push=1)
    t = S.t
    S.fx.add(t - 40, t + 12, lambda p, u, f: DC.mu_giap(p, vt[0], vt[1] + 62 * max(0, (f - t) / 12), .52), "fr"), S.fx.add(t + 13, t + 4000, lambda p, u, f: DC.mu_giap(p, vt[0], 1352, .52), "fr")
    S.nghi(.9)
    S.fx.add(S.t, S.t + 4000, lambda p, u, f, a=S.t: DC.thia(p, vt[0] - 150, 1356, -60 + 60 * min(1, (f - a) / 8), .8), "fr")
    CH.tr["thia"].set(S.t, 0), S.snd("thia_roi", 1.3, 6), S.nghi(1.0)
    CH.to(S.t, S.t + 30, "l", x=60), CH.run(S.t, S.t + 30, 9, 40), S.snd("buoc_chuot", .5)
    S.toan(-100, 2000, push=1), S.nghi(1.4)
    S.quay(1, "CH"), S.dang("CH", None, 7, a=(182, 0), b=(-2, 0), hd=-8, bc=6), S.snd("trong", .9), S.nghi(.9)
    TS.tr["sao"].set(S.t, 0), S.dang("TS", "stand", 6, bc=7)
    S.can("TS", 1000)
    S.noi("TS", "Con làm gì vậy? Tránh ra! Con sắp được làm người rồi mà!", 7, cx="sững sờ, cuống quýt", tay=False)
    S.can("CH", 620, push=.92), S.mat(4, "CH")
    S.noi("CH", "Con muốn làm người. Con muốn lắm, bác ạ. Con muốn lớn lên. Muốn được cao bằng cái cửa sổ kia.", 5, cx="nghẹn ngào, trẻ con", tay=False)
    S.toan(-80, 1700, push=.92)
    S.noi("CH", "Nhưng bạn ấy đã vá mũ cho con. Con không muốn bạn ấy phải sống trong cống. Phải sợ mùa đông… như chúng con.", 5, cx="khóc nhưng kiên định", tay=False)
    S.nghi(.5)
    # cả quân đoàn
    e = S.t
    S.fx.items = [(a, e if z == tv + 4000 else z, w, fn) for a, z, w, fn in S.fx.items]
    S.toan(-900, 2100, push=(-600, 1900))
    for i, (c, x) in enumerate((("C2", -80), ("C3", -230))):
        S.di(c, x, 14, dt=i * 12)
    S.noi("C2", "Con cũng không ạ.", 4, cx="lí nhí", tay=False, nghi=.15)
    S.noi("C3", "Cả con nữa.", 4, cx="lí nhí", tay=False, nghi=.3)
    S["C2"].to(S.t, S.t + 7, a=(182, 0), b=(-2, 0)), S["C3"].to(S.t + 4, S.t + 11, a=(182, 0), b=(-2, 0)), S.mat(4, "C2", "C3")
    S.toan(400, 3500, push=(200, 3300))
    linh.set(S.t, nhun=.9).to(S.t, S.t + 90, "io", x=300).to(S.t + 90, S.t + 95, nhun=0), linh.set(S.t + 96, F=1), S.snd("buoc_chuot", 1.1)
    S.dan("Từng con, từng con một, buông vũ khí. Cả quân đoàn từng liều mạng bảo vệ ông, giờ đứng chắn trước mặt ông.", cx="xúc động dâng dần")
    S.snd("thia_roi", 1.2), S.snd("thia_roi", .8, 5), S.snd("thia_roi", .7, 11), S.nghi(.9)
    linh.set(S.t, vis=0), tay.set(S.t, vis=1)
    S.can("TS", 1000), S.mat(8, "TS"), TS.jitter(S.t, S.t + 60, 2)
    S.noi("TS", "Ta làm tất cả… là vì các con…", 5, cx="vỡ òa", tay=False)
    S.can("CH", 640), S.mat(5, "CH"), S.dang("CH", "stand", 8)
    S.noi("CH", "Chúng con biết. Nên bác ơi… mình dừng lại thôi.", 3, cx="dịu dàng, rưng rưng", tay=False, nghi=.7)
    # hạ sáo
    S.nhac("oa_khoc")
    S.toan(250, 2700, push=(280, 2200))
    S.mau("ngay"), S.dang("TS", "quy", 20, bc=5), S.snd("khoc_nam", 1, 14), S.nghi(1.8)
    S.di("CH", 330, 10), S.di("TO", 190, 9), S.dang("CH", None, 8, 28, a=(-20, 0), b=(-30, 0)), S.mat(3, "TO")
    S.di("T1", -120, 14, chay=True), S.di("T2", -420, 14, chay=True), S.nghi(2.6)
    S.can("CH", 700)
    S.noi("CH", "Bác đừng khóc. Được ở với bác, làm chuột… cũng vui mà.", 3, cx="dỗ dành", tay=False)
    S.toan(330, 2300, push=.93)
    S.noi("TS", "Bác xin lỗi. Xin lỗi các con. Xin lỗi cả các cháu nữa.", 5, cx="nức nở", tay=False)
    S.noi("TO", "Cháu không giận bác đâu. Nhưng mà… cháu nhớ mẹ rồi.", 4, cx="nhỏ nhẹ", tay=False)
    S.noi("TS", "Ừ. Để bác đưa các cháu về nhà.", 3, cx="gạt nước mắt", tay=False, nghi=.7)
    S.toan(-2600, 2750, push=1)
    S.dang("CC", "stand", 8, bc=5), S.mat(5, "MC", "VB")
    S.noi("MC", "Smash… cậu khóc à?", 5, cx="sụt sịt", tay=False)
    S.noi("VB", "Không. Đây là… mồ hôi mắt.", 5, cx="khóc rưng rức", tay=False)
    S.noi("CC", "Sắp có ba trăm đồng vàng… mà sao tôi chẳng thấy vui tí nào.", 4, cx="lặng lẽ", tay=False)
    S.toan(100, 3300, push=(150, 2800)), S.nghi(2.2)
    DC.den(S.fx, S.t - 14, S.t + 12, S.rect, 20, 0), S.nghi(.5)
    return S


# ============================================================================================== 10
def c10():
    S = Canh("C10", "lang", ("CH", "TO", "ME", "TS", "TL", "D2", "D1", "CC", "MC", "VB", "T1"), meo=True)
    CH, TO, ME, TS, TL, CC, MC, VB = (S[c] for c in ("CH", "TO", "ME", "TS", "TL", "CC", "MC", "VB"))
    MB = S.meo
    MB.set(1, vis=0), CH.set(1, vis=0), CH.tr["mu"].set(1, 3)
    linh = Dam(S, ["L1", "L4", "L2", "L4"], 26, 2300, 51, (1290, 1420), 1, -3400)
    tre = Dam(S, ["T1", "T2", "T3"], 7, 1700, 52, (1280, 1300), 1, -2500, sc=.86, deu=True)
    DC.den(S.fx, 1, 24, S.rect, 0, 22), S.nhac("binh_minh")
    S.dat("ME", 700, -1, 5), S.dat("TL", 1350, -1, 1), S.dat("D1", 1850, -1, 7), S.dat("D2", 2250, -1, 7), S.dat("TO", -1500, 1, 2), S.dat("T1", -3600, 1, 2)
    S.dat("TS", -2500, 1, 4), S.dat("CC", -1950, 1, 2), S.dat("MC", -2900, 1, 2), S.dat("VB", -3500, 1, 2)
    linh.set(1, nhun=.9).to(1, 100, "l", x=-2500).to(100, 104, nhun=0), tre.set(1, nhun=.9).to(1, 90, "l", x=-1700)
    for c, d in (("CC", 700), ("MC", 850), ("VB", 950), ("TS", 900)):
        S.di(c, S[c].tr["x"].at(1) + d, 9)
    S.toan(-700, 3700, push=(-300, 3300)), S.nghi(.8)
    S.dan("Sáng hôm sau, bọn trẻ trở về. Cùng một người thổi sáo. Và cả một quân đoàn chuột.", cx="nhẹ nhõm")
    S.toan(200, 2300, push=.92)
    S.noi("TO", "Mẹ ơi!", 2, cx="gọi to", tay=False, nghi=.05)
    S.di("TO", 380, 24, chay=True), S.di("ME", 560, 8), S.nghi(1.5), S.dang("ME", "quy", 7, bc=5), S.dang("ME", None, 8, 6, a=(30, 0), b=(40, 10)), S.dang("TO", None, 5, a=(10, -10), b=(-10, -30))
    S.noi("ME", "Tôm! Con của mẹ!", 5, cx="òa khóc mừng rỡ", tay=False, nghi=.9)
    S.dang("ME", "stand", 10, bc=3), S.dat("CH", -500, 1, 1), S.di("CH", 130, 14), S.nghi(1.6), S.quay(-1, "TO")
    S.toan(300, 1900, push=.95)
    S.noi("TO", "Mẹ ơi, đây là bạn con. Bạn ấy là đại tướng đấy!", 2, cx="khoe", tay=False)
    S.mat(7, "ME"), S.nghi(.7)
    S.noi("ME", "Chào… đại tướng. Cảm ơn cháu đã bảo vệ Tôm.", 3, cx="bỡ ngỡ rồi dịu dàng", tay=False)
    S.can("CH", 640), S.mat(8, "CH"), S.nghi(.5)
    S.noi("CH", "Dạ… không có gì ạ.", 3, cx="ngượng nghịu", tay=False, nghi=.6)
    S.nhac("tram_lang")
    S.toan(300, 3500)
    S.dang("ME", "stand", 10), S.quay(1, "ME", "TO", dt=6)
    S.mat(6, "MC"), S.di("MC", -350, 14)
    S.noi("MC", "Ông trưởng làng. Giờ thì kể cho cả làng nghe chuyện mùa đông năm ấy đi.", 6, cx="nghiêm")
    S.can("TL", 1100), S.mat(8, "TL"), TL.jitter(S.t, S.t + 20, 3), S.nghi(1.0)
    S.toan(1900, 2300), S.mat(4, "D1", "D2")
    S.noi("D2", "Đêm đó… già có nghe tiếng ông ấy gõ cửa. Già đã nằm im, giả vờ ngủ.", 5, cx="ân hận, khóc", tay=False)
    S.toan(500, 3500, push=(600, 3000))
    S.dang("TL", "cui", 14, bc=5), S.dang("D1", "cui", 14, 8, bc=4), S.dang("D2", "cui", 14, 14)
    S.di("TS", -30, 10)
    S.noi("TL", "Là lỗi của tôi. Món nợ năm xưa, cả gốc lẫn lãi… làng xin trả. Chỉ tiếc là… muộn quá rồi.", 5, cx="nghẹn, cúi đầu", tay=False)
    S.noi("D1", "Cả làng mình nợ ông ấy. Nợ cả lũ trẻ nữa.", 4, cx="hổ thẹn", tay=False)
    S.nghi(1.0)
    S.can("TS", 1100)
    S.noi("TS", "Muộn. Nhưng số tiền này… vẫn mua được một mùa đông ấm cho các con ta.", 4, cx="bao dung, mệt mỏi")
    S.dang("TL", "stand", 10, bc=4), S.dang("D1", "stand", 10), S.dang("D2", "stand", 10)
    # tiền thưởng
    S.nhac("hai", .8)
    S.an("ME", "TO", "CH"), S.dat("CC", -500, 1, 2), S.dat("MC", -950, 1, 2), S.dat("VB", -1500, 1, 2), TS.set(S.t, x=760), S.quay(-1, "TS"), S.dat("TL", 1250, -1, 2)
    S.toan(-650, 2700)
    tt = S.t
    S.tui = 10 ** 9
    S.fx.add(tt, tt + 1400, lambda p, u, f: DC.tui_tien(p, *CC.pos(f, "hb"), 1.0) if f < S.tui else None, "fr"), S.dang("CC", "cam", 4)
    S.snd("xu", 1.2)
    S.noi("CC", "Ba trăm đồng vàng! Anh em ơi, giàu rồi!", 2, cx="sung sướng", tay=False)
    S.noi("VB", "Ba trăm cái đùi gà…", 5, cx="mơ màng", tay=False)
    S.toan(-2300, 2900, push=1), S.nhac("am_ap"), S.nghi(1.6)
    S.can("CC", 1350, push=.88), S.mat(8, "CC"), S.quay(-1, "CC"), S.nghi(1.2), S.mat(4, "CC"), S.nghi(.7)
    S.noi("CC", "Thủ lĩnh thiên tài… vừa có một quyết định. Cực kỳ… ngu ngốc.", 3, cx="thở dài, ấm áp", tay=False)
    S.toan(-100, 2700, push=1), S.di("CC", 90, 13), S.nghi(1.9)
    S.dang("CC", "chi", 7), S.nghi(.35)
    S.tui = S.t
    S.fx.add(S.t, S.t + 1000, lambda p, u, f: DC.tui_tien(p, *TS.pos(f, "hb"), 1.0), "fr"), S.dang("TS", "cam", 6, bc=7), S.snd("xu", 1)
    S.noi("CC", "Cầm lấy đi bác. Tìm cho bọn nhỏ một cơ hội khác.", 3, cx="chân thành", tay=False)
    S.can("TS", 1050), S.mat(7, "TS"), S.nghi(.5)
    S.noi("TS", "Cậu cho thật sao? Đó là tất cả những gì các cậu có.", 7, cx="sững sờ", tay=False)
    S.can("CC", 1350), S.dang("CC", "scratch", 8)
    S.noi("CC", "Thủ lĩnh thiên tài không cần tiền. Thủ lĩnh thiên tài cần… thôi, bác cầm nhanh đi, kẻo tôi đổi ý!", 8, cx="oai rồi cuống", tay=False)
    S.can("TS", 1050), S.mat(5, "TS"), S.dang("CC", "stand", 8), S.nghi(1.3)
    S.doi("MC", "VB", w=1900)
    S.noi("MC", "Quyết định thông minh nhất đời cậu đấy.", 3, cx="mỉm cười, tự hào")
    S.noi("VB", "Tạm biệt nhé… ba trăm cái đùi gà.", 5, cx="nức nở", tay=False, nghi=.6)
    # ---- đường chiều
    DC.den(S.fx, S.t - 8, S.t + 14, S.rect, 8, 14)
    S.fx.items = [(a, min(z, S.t - 1) if z == tt + 1400 or w == "fr" and z > S.t + 200 else z, w, fn) for a, z, w, fn in S.fx.items]
    S.sang("duong_chieu"), S.nhac("ket_nhe")
    S.an("TS", "TL", "D1", "D2", "T1"), linh.set(S.t, vis=0), tre.set(S.t, vis=0)
    for c, x in (("CC", -700), ("MC", -1200), ("VB", -1750)):
        S.dat(c, x, 1, 1), S.di(c, x + 1100, 8)
    S.theo("MC", 2900, 0), S.nghi(.6)
    S.noi("CC", "Thế là lại trắng tay.", 4, cx="thở dài", tay=False)
    S.noi("VB", "Lại súp nước lã.", 4, cx="não nề", tay=False, nghi=.4)
    CH.cuoi.append((S.t, 99999, MB)), CH.set(S.t, "stand", vis=1).face(S.t, 6)
    MB.set(S.t, vis=1, x=-2900, F=1, di=1.6).to(S.t, S.t + 85, "l", x=-1500).to(S.t + 85, S.t + 92, di=0)
    S.noi("CH", "Đứng lại! Ba tên khổng lồ kia! Đứng lại!", 6, cx="gọi với, hổn hển", tay=False, nghi=.1)
    tq = S.t
    for c, x in (("CC", 500), ("MC", 0), ("VB", -560)):
        a = S[c]
        a.run_ = [q for q in a.run_ if q[0] < tq - 200 or q[1] < tq] or a.run_
        a.set(tq, "stand", x=min(a.tr["x"].at(tq), x)), a.set(tq + 4, F=-1).face(tq, 7)
        a.run_ = [(p, min(q, tq), r, z) for p, q, r, z in a.run_]
    S.toan(-750, 3300, push=(-900, 2700)), S.snd("meo", 1), S.nghi(1.6)
    S.can("CH", 760, push=.95)
    hd = S.t
    S.fx.add(hd, hd + 150, lambda p, u, f: DC.to_giay(p, CH.pos(f, "hb")[0] + 24, CH.pos(f, "hb")[1] - 24, .42, -8, "hd"), "fr"), S.dang("CH", None, 6, b=(-25, 0), a=(-10, 0), bc=2), S.snd("giay", 1)
    S.noi("CH", "Bọn tớ có một nhiệm vụ mới! Có hợp đồng đàng hoàng!", 2, cx="hãnh diện", tay=False)
    DC.the_giay(S.fx, S.t, S.t + 900, S.rect, "hd")
    ta = S.t
    S.ghi("hopdong", "NHIỆM VỤ MỚI", 30, dt=8, dong="Tìm phương pháp giúp những đứa trẻ mồ côi\\Ntrở lại thành người\\Nmà không phải hy sinh bất kỳ ai.", thuong="Tiền thưởng: Ba miếng phô mai.")
    S.noi("MC", "Nhiệm vụ mới. Tìm phương pháp giúp những đứa trẻ mồ côi trở lại thành người… mà không phải hy sinh bất kỳ ai.", 3, cx="đọc chậm, xúc động", tay=False)
    S.noi("CC", "Thế còn… tiền thưởng thì sao?", 7, cx="hồi hộp", tay=False)
    S.noi("CH", "Ba miếng phô mai! Loại ngon hẳn hoi!", 2, cx="dõng dạc", im=True, nghi=.5)
    S.fx.items = [(a, S.t if z == ta + 900 else z, w, fn) for a, z, w, fn in S.fx.items]
    S.chu[-1]["f1"] = S.t
    S.nhac("im")
    S.toan(100, 2700, push=.94)
    S.mat(9, "CC"), S.dang("CC", "ko", 9, 22, e="i"), S.snd("roi", 1.2, 31), S.cam.shake(S.t + 31, 40, 9), S.dang("MC", None, 7, 14, b=(-75, 0), hd=14, bc=4), S.snd("coc", 1, 4), S.nghi(2.2)
    pm = S.t
    S.noi("VB", "Tôi nhận!", 2, cx="chốt ngay, hớn hở", tay=False, nghi=.15)
    S.can("VB", 1150, push=1)
    VB.to(S.t, S.t + 8, b=(20, -95)), S.fx.add(S.t, S.t + 26, lambda p, u, f: DC.pho_mai(p, *VB.pos(f, "hb"), .9, 20), "fr"), S.nghi(1.0), S.snd("nhai", 1.3)
    VB.osc("hd", S.t, S.t + 40, 5, 7), VB.to(S.t, S.t + 10, b=(VB.rest["bU"], VB.rest["bL"])), S.nghi(.9)
    S.noi("VB", "Ngon. Coi như tạm ứng.", 2, cx="vừa nhai vừa nói", tay=False)
    S.toan(0, 2900, push=1)
    S.noi("CC", "Smash!", 6, cx="gào lên", tay=False, nghi=.05), S.noi("MC", "Smash!", 6, cx="gào lên", tay=False, nghi=.4)
    # ---- khép phim
    DC.den(S.fx, S.t - 5, S.t + 9, S.rect, 5, 9)
    S.nhac("ket")
    for c, x in (("CC", -500), ("MC", -980), ("VB", -1520)):
        S.dat(c, x, 1, 2), S.di(c, x + 6 * 470, 6)
    CH.set(S.t, "stand"), CH.face(S.t, 2), MB.set(S.t, x=-3900, di=.8, F=1).to(S.t, S.t + 470, "l", x=-3900 + 6 * 470)
    linh2 = Dam(S, ["L1", "L2", "L3", "L4", "L1", "L2"], 40, 2300, 61, (1285, 1425), 1, -2900)
    linh2.set(1, vis=0), linh2.set(S.t, vis=1, nhun=1).to(S.t, S.t + 470, "l", x=-2900 + 6 * 470)
    S.toan(-900, 3000, push=(-300, 3700)), S.snd("buoc_chuot", .9), S.nghi(.9)
    S.dan("Và thế là, ba thợ săn nghèo nhất vương quốc lại lên đường. Phía sau họ… là cả một quân đoàn.", cx="ấm áp")
    S.theo(MB, 1500, 0, .12)
    S.dan("Còn bạn, nếu nghe ai đó nói rằng, quá đơn giản… thì hãy cẩn thận nhé.", cx="hóm hỉnh")
    S.nghi(1.4)
    S.toan(MB.tr["x"].at(S.t) + 1100, 3900, push=1), S.nghi(1.6)
    iris(S.fx, S.t, S.t + 34, S.rect, lambda f: (MB.yen(f)[0], G - MB.yen(f)[1] - 60)), S.nghi(1.45)
    DC.den(S.fx, S.t, S.t + 200, S.rect, 0, 0), S.ghi("het", "HẾT TẬP 1", 4, dt=4), S.nghi(4.6)
    return S


CANH = dict(C01=c01, C02=c02, C03=c03, C04=c04, C05=c05, C06=c06, C07=c07, C08=c08, C09=c09, C10=c10)
