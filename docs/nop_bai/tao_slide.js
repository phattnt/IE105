// Slide trình bày IE105, phong cách tối giản: nền trắng, ít chữ, số liệu lớn, chi tiết nằm trong ghi chú người nói.
// Mọi số chép từ file kết quả trong repo (cùng nguồn với tao_bao_cao.js; xem docs/DINH_HUONG.md).
// Không dùng bảng hay biểu đồ của PowerPoint: hàng bảng tự giãn và nhãn biểu đồ tự xếp lại khi mở, dễ đè lên chữ khác.
// So sánh được vẽ bằng thanh hình học có kích thước cố định. Soát bố cục bằng kiem_bo_cuc_slide.py sau mỗi lần dựng.
// Không sửa tay file .pptx: sửa script này rồi chạy lại.
//   NODE_PATH=<node_modules có pptxgenjs 4.x> SKILL=<thư mục skill pptx> node docs/nop_bai/tao_slide.js
// SKILL (thư mục có scripts/apply_theme.js) là tuỳ chọn: thiếu thì vẫn ra file, nhưng màu theme là bảng màu mặc định của Office.
const path = require("path");
const pptxgen = require("pptxgenjs");
const applyTheme = process.env.SKILL
  ? require(path.join(process.env.SKILL, "scripts", "apply_theme.js")).applyTheme
  : async () => console.warn("SKILL chưa đặt: bỏ qua bước ghi màu theme");

// Xanh ngọc = mức dòng, kết quả đạt; hổ phách = mức hàm, điểm cần chú ý; xám = đối chứng, hướng đã dừng.
const COL = { ink: "111827", body: "374151", muted: "6B7280", faint: "9CA3AF", hair: "E5E7EB", soft: "F3F4F6", gray: "CBD0D6",
  teal: "0F766E", tealSoft: "E6F2F0", amber: "B45309", amberSoft: "FBF0E4" };
const THEME = {
  name: "IE105 Minimal", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: COL.ink, lt1: "FFFFFF", dk2: "1F2937", lt2: COL.soft, accent1: COL.teal, accent2: COL.amber,
    accent3: COL.faint, accent4: COL.body, accent5: COL.muted, accent6: COL.gray, hlink: COL.teal, folHlink: "6D28D9" },
};
const MX = 0.6;            // lề trái và phải
const CW = 10 - 2 * MX;    // bề rộng vùng nội dung
const FOOT = "IE105.R12 · Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn";

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "IE105 – Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn";
pres.author = "Trần Nguyễn Thuận Phát, Nguyễn Nhân Tiến Phát, Trịnh Tấn Phát, Lê Trọng Phát";
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "BIA", background: { color: "FFFFFF" }, objects: [] });
pres.defineSlideMaster({
  title: "NOIDUNG", background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.6, w: CW, h: 0.62, fontSize: 28, bold: true, color: C.text1, valign: "top", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: MX, y: 5.22, w: 6.0, h: 0.22, fontSize: 10, color: COL.faint, margin: 0, valign: "top" } } },
  ],
  slideNumber: { x: 8.9, y: 5.22, w: 0.5, h: 0.22, fontSize: 10, color: COL.faint, align: "right", margin: 0 },
});

let nObj = 0;
const oname = (s) => `${s} ${++nObj}`;
// Hộp chữ: lề trong bằng 0, căn trên, không tự co chữ. Kích thước hộp đặt dư; kiem_bo_cuc_slide.py báo khi chữ cần nhiều chỗ hơn.
const NBSP_UNIT = /(\d[\d.,%]*) (token|dòng|cặp|hàm|điểm|GB|lần)/g;
const keepUnits = (t) => t.replace(NBSP_UNIT, "$1\u00A0$2");
function txt(s, text, x, y, w, h, o = {}) {
  text = Array.isArray(text) ? text.map((r) => ({ ...r, text: keepUnits(r.text) })) : keepUnits(text);
  s.addText(text, { x, y, w, h, fontSize: o.size || 16, color: o.color || COL.ink, bold: !!o.bold, italic: !!o.italic,
    align: o.align || "left", valign: o.valign || "top", margin: 0, isTextBox: true, paraSpaceAfter: o.space || 0,
    charSpacing: o.cs, objectName: oname(o.name || "chữ") });
}
function slide(sec, kick, title) {
  const s = pres.addSlide({ masterName: "NOIDUNG", sectionTitle: sec });
  txt(s, kick, MX, 0.3, CW, 0.24, { size: 11, bold: true, color: COL.muted, cs: 1.5, name: "nhãn mục" });
  s.addText(title, { placeholder: "title" });
  return s;
}
function stat(s, x, y, w, big, label, color, bigSize = 48, labelH = 0.95) {
  const bh = (bigSize * 1.3) / 72;
  txt(s, big, x, y, w, bh, { size: bigSize, bold: true, color: color || COL.teal, name: `số ${big}` });
  txt(s, label, x, y + bh + 0.06, w, labelH, { size: 14, color: COL.body, name: `nhãn ${big}` });
}
function panel(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill }, line: { color: fill }, objectName: oname("khung") });
}
function rect(s, x, y, w, h, color, name) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color }, line: { color }, objectName: oname(name || "thanh") });
}
function hline(s, x, y, w, color) {
  s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: color || COL.hair, width: 0.75 }, objectName: oname("kẻ ngang") });
}
function vline(s, x, y, h, color, dash) {
  s.addShape(pres.shapes.LINE, { x, y, w: 0, h, line: { color: color || COL.ink, width: 1, dashType: dash ? "dash" : "solid" }, objectName: oname("kẻ dọc") });
}
function arrowRight(s, x, y, w) {
  s.addShape(pres.shapes.LINE, { x, y, w, h: 0, line: { color: COL.faint, width: 1.5, endArrowType: "triangle" }, objectName: oname("mũi tên") });
}
function circleNum(s, x, y, d, n, color) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color }, objectName: oname(`vòng ${n}`) });
  txt(s, String(n), x, y, d, d, { size: 15, bold: true, color: "FFFFFF", align: "center", valign: "middle", name: `số vòng ${n}` });
}
// Thanh ngang. rows = [nhãn, giá trị, màu, chữ hiển thị]. Có giá trị âm thì vẽ trục 0; valueX cố định cột số khi cần tránh đường ngưỡng.
function hbars(s, rows, { x, y, labelW, barW, rowH, min = 0, max, valueX, valueW = 1.3, inside = false, labelSize = 14, valueSize = 16 }) {
  const span = max - min;
  const zero = x + labelW + (barW * -min) / span;
  if (min < 0) vline(s, zero, y, rowH * rows.length, COL.faint);
  rows.forEach(([label, value, color, shown], i) => {
    const yy = y + i * rowH;
    txt(s, label, x, yy, labelW - 0.2, rowH, { size: labelSize, align: "right", valign: "middle", color: COL.body, name: `nhãn thanh ${i}` });
    const w = (barW * Math.abs(value)) / span;
    if (w > 0.01) rect(s, value >= 0 ? zero : zero - w, yy + rowH * 0.22, w, rowH * 0.56, color, `thanh ${i}`);
    if (inside && w > 0.9) {
      txt(s, shown, zero + w - 1.0, yy + rowH * 0.22, 0.9, rowH * 0.56, { size: valueSize, bold: true, color: "FFFFFF", align: "right", valign: "middle", name: `giá trị ${i}` });
      return;
    }
    const vx = valueX !== undefined ? valueX : zero + Math.max(w, 0) * (value >= 0 ? 1 : 0) + 0.12;
    txt(s, shown, vx, yy, valueW, rowH, { size: valueSize, bold: true, color: color === COL.gray ? COL.muted : color, valign: "middle", name: `giá trị ${i}` });
  });
}
// Hình minh hoạ lặp lại: một đoạn mã thu nhỏ, dòng thứ `hl` được tô như dòng lỗi được chỉ ra.
function codeMotif(s, x0, y0, hl) {
  const lines = [[0, 1.2], [0.25, 1.6], [0.25, 1.3], [0.5, 0.9], [0.5, 1.7], [0.25, 1.5], [0.5, 1.1], [0.25, 1.5], [0, 0.7]];
  lines.forEach(([ind, w], i) => {
    const y = y0 + i * 0.3;
    if (i === hl) s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0 - 0.12, y: y - 0.08, w: 2.42, h: 0.28, rectRadius: 0.06, fill: { color: COL.amberSoft }, line: { color: COL.amberSoft }, objectName: oname("dòng được chỉ ra") });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x0 + ind, y, w, h: 0.12, rectRadius: 0.06, fill: { color: i === hl ? COL.amber : COL.hair }, line: { color: i === hl ? COL.amber : COL.hair }, objectName: oname("dòng mã") });
  });
}
function bottomLine(s, text, color) { txt(s, text, MX, 4.4, CW, 0.5, { size: 15, color: color || COL.ink, name: "câu kết" }); }
function source(s, text) { txt(s, text, MX, 4.96, CW, 0.2, { size: 10, italic: true, color: COL.faint, name: "nguồn" }); }

// ==================================================================== Bìa
pres.addSection({ title: "Mở đầu" });
let s = pres.addSlide({ masterName: "BIA", sectionTitle: "Mở đầu" });
txt(s, "ĐỒ ÁN MÔN HỌC · IE105.R12", MX, 0.7, 6.2, 0.28, { size: 12, bold: true, color: COL.teal, cs: 2, name: "nhãn bìa" });
txt(s, "Phát hiện lỗ hổng C/C++\nchỉ từ mã nguồn", MX, 1.1, 6.2, 1.4, { size: 36, bold: true, name: "tên đề tài" });
txt(s, "Từ LineVul đến hai bài toán tách biệt: định vị dòng lỗi và phát hiện hàm có lỗ hổng", MX, 2.65, 6.0, 0.7, { size: 17, color: COL.muted, name: "phụ đề" });
codeMotif(s, 7.1, 1.0, 4);
txt(s, [
  { text: "Môn: Nhập môn bảo đảm và an ninh thông tin – IE105.R12 · Giảng viên: Nguyễn Tấn Cầm", options: { breakLine: true } },
  { text: "Nhóm: Trần Nguyễn Thuận Phát · Nguyễn Nhân Tiến Phát · Trịnh Tấn Phát · Lê Trọng Phát", options: { breakLine: true } },
  { text: "Khoa Khoa học và Kỹ thuật Thông tin · Trường Đại học Công nghệ Thông tin – ĐHQG-HCM · 12/2026" },
], MX, 3.95, CW, 1.1, { size: 12, color: COL.muted, space: 4, name: "thông tin nhóm" });
s.addNotes("Đề tài được thầy giao là LineVul. Bài trình bày gồm sáu phần: đề tài và các vấn đề phát hiện được, lý do tách bài toán thành hai phần, kết quả ở mức dòng (đạt), các hướng tiếp cận ở mức hàm (phần lớn cho kết quả âm), điểm nghẽn tìm được, và kết quả cuối cùng.");

// ==================================================================== Nội dung
s = slide("Mở đầu", "NỘI DUNG", "Nội dung trình bày");
[["01", "Đề tài và các vấn đề phát hiện được"], ["02", "Vì sao tách thành hai bài toán"], ["03", "Mức dòng: định vị dòng lỗi"],
 ["04", "Mức hàm: các hướng đã thử"], ["05", "Điểm nghẽn và cách hỏi mới"], ["06", "Kết quả cuối cùng và kết luận"]].forEach(([n, t], i) => {
  const x = MX + Math.floor(i / 3) * 4.5, y = 1.55 + (i % 3) * 1.0;
  txt(s, n, x, y, 0.75, 0.55, { size: 28, bold: true, color: COL.teal, name: `mục ${n}` });
  txt(s, t, x + 0.85, y + 0.08, 3.5, 0.8, { size: 17, name: `tên mục ${n}` });
});
s.addNotes("Sáu phần đi theo đúng trình tự đồ án đã làm: bắt đầu từ LineVul, tìm ra vấn đề, tách bài toán, giải từng phần, rồi tổng kết.");

// ==================================================================== 01 Đề tài và vấn đề
pres.addSection({ title: "01 Đề tài và vấn đề" });
s = slide("01 Đề tài và vấn đề", "01 · ĐỀ TÀI", "Đề tài: LineVul");
txt(s, "Một mô hình, hai nhiệm vụ", MX, 1.5, 4.5, 0.4, { size: 20, bold: true });
txt(s, [
  { text: "CodeBERT đọc 512 token đầu của hàm", options: { bullet: true, breakLine: true } },
  { text: "Phân loại hàm có lỗ hổng hay không", options: { bullet: true, breakLine: true } },
  { text: "Điểm dòng lấy từ trọng số chú ý", options: { bullet: true } },
], MX, 2.05, 4.5, 1.6, { size: 16, space: 8, color: COL.body, name: "cách LineVul làm" });
panel(s, 5.3, 1.45, 4.1, 1.25, COL.amberSoft);
txt(s, "MỨC HÀM", 5.55, 1.62, 3.6, 0.26, { size: 12, bold: true, color: COL.amber, cs: 1.5 });
txt(s, "Hàm này có lỗ hổng hay không?", 5.55, 1.95, 3.7, 0.65, { size: 17, bold: true });
panel(s, 5.3, 2.9, 4.1, 1.25, COL.tealSoft);
txt(s, "MỨC DÒNG", 5.55, 3.07, 3.6, 0.26, { size: 12, bold: true, color: COL.teal, cs: 1.5 });
txt(s, "Nếu có, nên xem dòng nào trước?", 5.55, 3.4, 3.7, 0.65, { size: 17, bold: true });
bottomLine(s, "Điều kiện xuyên suốt: chỉ dùng mã nguồn, chạy được trên máy 15–20 GB VRAM.", COL.muted);
source(s, "Fu và Tantithamthavorn, LineVul, MSR 2022");
s.addNotes("LineVul đảm nhận cả hai nhiệm vụ bằng một mô hình: điểm dòng không được học riêng mà lấy từ trọng số chú ý của bộ phân loại hàm. Đồ án kế thừa hai câu hỏi này nhưng kiểm chứng lại mọi giả định: mô hình có đọc được toàn bộ hàm không, chỉ số có đo đúng không, và điểm theo dòng có nhất thiết phải gắn với kết quả phân loại hàm hay không. Khi suy luận, mô hình không được thấy thông điệp commit, mô tả CVE hay bản vá.");

s = slide("01 Đề tài và vấn đề", "01 · DỮ LIỆU VÀ CÁCH ĐO", "Dữ liệu và cách đo");
stat(s, MX, 1.45, 2.8, "564", "cặp kiểm thử PrimeVul (bản lỗi – bản đã vá)", COL.ink, 36, 0.6);
stat(s, 3.6, 1.45, 2.8, "25.911", "hàm trong tập kiểm thử PrimeVul", COL.ink, 36, 0.6);
stat(s, 6.6, 1.45, 2.8, "90 + 145", "cặp vá sau mốc 06/2026, do nhóm tự thu thập", COL.ink, 36, 0.6);
[["Net", "% cặp đúng cả hai phiên bản − % cặp sai ngược (0 là đoán)"],
 ["Hunk±2 Top-3", "có ít nhất 1 trong 3 dòng gợi ý cách dòng bị sửa ≤ 2 dòng"],
 ["Đối chứng", "quy tắc độ dài, chọn ngẫu nhiên; xử lý như mô hình"],
 ["Ngưỡng đạt", "đặt trước khi chạy; mức hàm cần Net ≥ +14"]].forEach(([t, d], i) => {
  const y = 3.2 + i * 0.4;
  hline(s, MX, y - 0.04, CW);
  txt(s, t, MX, y, 2.0, 0.34, { size: 15, bold: true, color: COL.teal, name: `chỉ số ${i}` });
  txt(s, d, 2.7, y, 6.7, 0.34, { size: 15, color: COL.body, name: `định nghĩa ${i}` });
});
s.addNotes("PrimeVul cung cấp các cặp bản lỗi và bản đã vá; SecVulEval dùng để đối chiếu nhãn dòng. Bộ cặp mới do đồ án tự xây dựng: các cặp được vá sau mốc giới hạn kiến thức của mô hình, nên mô hình chưa thể thấy bản vá khi tiền huấn luyện. Net là chỉ số chính ở mức hàm, Hunk±2 Top-3 là chỉ số chính ở mức dòng. Mọi đối chứng được xử lý theo cùng quy trình với mô hình.");

s = slide("01 Đề tài và vấn đề", "01 · TÁI HIỆN", "Chạy lại LineVul trên PrimeVul");
stat(s, MX, 1.5, 2.8, "43,4%", "dòng lỗi nằm trong 512 token đầu mà LineVul đọc được", COL.amber);
stat(s, 3.6, 1.5, 2.8, "7 / 6", "cặp đúng cả hai phiên bản / cặp sai ngược, trên 564 cặp", COL.amber);
stat(s, 6.6, 1.5, 2.8, "0,0%", "Exact Top-10 ở 132 hàm dài bị cắt mất toàn bộ dòng lỗi", COL.amber);
bottomLine(s, "Kết quả theo cặp gần như tung đồng xu, và LineVul không thấy dòng lỗi trong các hàm dài.");
source(s, "Nguồn: exp1, experiments/RESULTS.md");
s.addNotes("Dùng checkpoint LineVul gốc, huấn luyện trên Big-Vul, không huấn luyện lại. ROC-AUC trên toàn tập kiểm thử là 0,73. Nhóm 132 hàm dài là các hàm mà 512 token đầu không chứa dòng lỗi nào, nên LineVul không thể chỉ ra đúng. Đây là lý do đầu tiên để chuyển sang cửa sổ trượt.");

s = slide("01 Đề tài và vấn đề", "01 · VẤN ĐỀ", "Bảy vấn đề phát hiện được");
[["V1", "Giới hạn 512 token", "chỉ 43,4% dòng lỗi được đọc tới"],
 ["V2", "Không khái quát sang PrimeVul", "7 cặp đúng, 6 cặp sai ngược / 564"],
 ["V3", "Lối tắt độ dài", "đếm ký tự đạt ROC-AUC 0,8121"],
 ["V4", "Chỉ số toàn tập gây hiểu nhầm", "VD-S chọn ngưỡng trên tập kiểm thử"],
 ["V5", "Mô hình nhớ bản vá", "+75,6 trước mốc; +6,7…+20,0 sau mốc"],
 ["V6", "Rò rỉ dữ liệu", "SecVulEval trùng 481/1.128 hàm"],
 ["V7", "Thiếu nhãn theo dòng", "37% hàm lỗi có bản vá chỉ thêm dòng"]].forEach(([k, t, d], i) => {
  const x = MX + Math.floor(i / 4) * 4.45, y = 1.45 + (i % 4) * 0.8;
  txt(s, k, x, y, 0.55, 0.32, { size: 16, bold: true, color: COL.amber, name: `mã ${k}` });
  txt(s, t, x + 0.6, y, 3.7, 0.32, { size: 16, bold: true, name: `vấn đề ${k}` });
  txt(s, d, x + 0.6, y + 0.33, 3.7, 0.28, { size: 13, color: COL.muted, name: `số liệu ${k}` });
});
txt(s, "→  Mỗi vấn đề thành một quy tắc đánh giá", MX + 4.45, 1.45 + 3 * 0.8, 4.35, 0.6, { size: 16, bold: true, color: COL.teal, name: "hệ quả" });
s.addNotes("V1, V2 từ exp1; V3, V4 từ exp3 và 5g: bản đã vá dài hơn bản lỗi ở 86,97% cặp; V5 từ 5g; V6 từ exp4 và 5d: SecVulEval trùng 481/1.128 hàm của các cặp kiểm thử PrimeVul, OpenVul rò rỉ 168/564 cặp; V7 từ exp4: 37% hàm lỗi PrimeVul có bản vá chỉ thêm dòng. Các thay đổi tương ứng: cửa sổ trượt, đối chứng độ dài, đánh giá theo cặp, bộ cặp vá sau mốc, lọc trùng.");

s = slide("01 Đề tài và vấn đề", "01 · VẤN ĐỀ V3", "Độ dài là một lối tắt lớn");
stat(s, MX, 1.5, 4.1, "86,97%", "số cặp kiểm thử PrimeVul có bản đã vá dài hơn bản lỗi", COL.amber, 54, 0.7);
stat(s, 5.3, 1.5, 4.1, "0,8121", "ROC-AUC của quy tắc chỉ đếm ký tự (mô hình huấn luyện lại: 0,83)", COL.amber, 54, 0.7);
bottomLine(s, "Vì vậy mọi kết quả đều kèm đối chứng độ dài và được đo trên cặp bản lỗi – bản đã vá.");
source(s, "Nguồn: exp3; 5g e4_fulltest_trivial; 5e primevul_audit.md");
s.addNotes("Huấn luyện lại LineVul trên PrimeVul (exp3) đạt ROC-AUC 0,83, nhưng hồi quy chỉ dùng độ dài cũng đạt 0,813. Một con số ROC-AUC cao mà không kèm đối chứng độ dài thì chưa thể nói mô hình thực sự nhận ra lỗi.");

s = slide("01 Đề tài và vấn đề", "01 · VẤN ĐỀ V5", "Điểm cao trên dữ liệu cũ do mô hình nhớ");
hbars(s, [
  ["Nhân Linux, vá trước mốc", 75.6, COL.amber, "+75,6"],
  ["Nhân Linux, vá sau mốc", 20.0, COL.gray, "+6,7 … +20,0"],
  ["Dự án khác, vá sau mốc", 44.4, COL.gray, "+37,8 … +44,4"],
], { x: MX, y: 1.5, labelW: 3.0, barW: 3.9, rowH: 0.7, max: 80, valueW: 2.0 });
txt(s, "Net theo câu trả lời có/không của LLM mạnh (Fable 5.2), đánh giá mù; độ dài thanh là lần chấm cao hơn", MX + 3.0, 3.66, 5.8, 0.45, { size: 12, color: COL.muted, name: "chú thích thanh" });
bottomLine(s, "→  Mô hình đã tiền huấn luyện phải được đo trên cặp vá sau mốc giới hạn kiến thức.", COL.teal);
source(s, "Nguồn: thử nghiệm 5g");
s.addNotes("Cùng một LLM, cùng nguồn nhân Linux và cùng quy tắc chọn cặp: cặp vá trước mốc đạt +75,6, cặp vá sau mốc chỉ +6,7 đến +20,0 qua hai lần chấm. Chỉ nhóm nhân Linux có cặp vá trước mốc. Với các dự án C/C++ khác, dù chỉ đọc thân hàm, LLM vẫn đạt +37,8 đến +44,4. Lý do nhóm nhân Linux thấp hơn vẫn là giả thuyết: có thể thông tin cần thiết nằm ngoài hàm.");

// ==================================================================== 02 Tách hai bài toán
pres.addSection({ title: "02 Tách hai bài toán" });
s = slide("02 Tách hai bài toán", "02 · TÁCH HAI BÀI TOÁN", "Hai bài toán khác nhau ở mọi khâu");
[[MX, COL.tealSoft, COL.teal, "MỨC DÒNG", ["Câu hỏi: xem dòng nào trước?", "Nhãn: dòng bị bản vá sửa", "Đối chứng: dòng dài nhất, ngẫu nhiên", "Chỉ số: Hunk±2 Top-3"]],
 [5.15, COL.amberSoft, COL.amber, "MỨC HÀM", ["Câu hỏi: hàm có lỗ hổng không?", "Nhãn: cặp bản lỗi – bản đã vá", "Đối chứng: quy tắc độ dài", "Chỉ số: Net trên cặp"]]].forEach(([x, fill, color, head, lines]) => {
  panel(s, x, 1.45, 4.25, 2.7, fill);
  txt(s, head, x + 0.3, 1.65, 3.7, 0.26, { size: 12, bold: true, color, cs: 1.5, name: `đầu ${head}` });
  txt(s, lines.map((t, i) => ({ text: t, options: { breakLine: i < lines.length - 1 } })), x + 0.3, 2.05, 3.8, 1.95, { size: 15, space: 10, name: `khâu ${head}` });
});
bottomLine(s, "LineVul gộp hai việc: khi hàm dài bị cắt thì điểm dòng cũng mất theo.", COL.muted);
s.addNotes("Hai bài toán khác nhau ở câu hỏi, nhãn huấn luyện, lối tắt cần ngăn, đối chứng và chỉ số. Lối tắt ở mức dòng là dòng dài, dòng trông nguy hiểm; ở mức hàm là độ dài hàm và việc nhớ bản vá. Nếu gộp chung như LineVul thì khó biết thất bại nằm ở đâu. Tách riêng giúp mỗi bài toán học đúng tín hiệu, so với đúng đối chứng, và thất bại của bài toán này không kéo theo bài toán kia.");

s = slide("02 Tách hai bài toán", "02 · BẰNG CHỨNG", "Thực nghiệm ủng hộ việc tách");
stat(s, MX, 1.5, 2.8, "47,6%", "cặp xếp đúng khi lấy điểm dòng cao nhất làm điểm hàm (50% là đoán)", COL.muted);
stat(s, 3.6, 1.5, 2.8, "0,00", "chênh lệch Net khi cho LLM 9B gợi ý dòng thật thay vì gợi ý ngẫu nhiên", COL.muted);
stat(s, 6.6, 1.5, 2.8, "52,4%", "Hunk±2 Top-3 của mô hình 7B học mức hàm, không hơn mô hình nhỏ (56,3%)", COL.muted);
bottomLine(s, "Định vị dòng và phát hiện ở mức hàm cần những tín hiệu học khác nhau.");
source(s, "Nguồn: 5a pair_protocol.json; 5b README; 5f qwen_line_occlusion.md");
s.addNotes("Mô hình định vị dòng chỉ ra đúng vị trí, nhưng chính điểm số đó không phân biệt được bản lỗi với bản đã vá. Gợi ý dòng tốt hơn (41,0% so với 29,5% trúng dòng lỗi, chưa có khoảng tin cậy) cũng không giúp LLM phát hiện ở mức hàm. Ngược lại, học phân loại hàm không giúp định vị dòng tốt hơn (52,4 so với 56,3, chưa có khoảng tin cậy cho hiệu số). Một cách giải thích hợp lý, chưa kiểm chứng riêng: mô hình định vị dòng học được những chỗ thường có lỗi, mà những chỗ này có ở cả hai phiên bản.");

// ==================================================================== 03 Mức dòng
pres.addSection({ title: "03 Mức dòng" });
s = slide("03 Mức dòng", "03 · MỨC DÒNG", "Cách làm: học nhãn của từng dòng");
const steps = ["Cửa sổ trượt 2048 token", "ModernBERT-base chấm điểm từng dòng", "NMS chọn các vùng khác nhau", "Giữ 3 dòng đáng nghi nhất"];
steps.forEach((t, i) => {
  const x = MX + i * 2.25;
  circleNum(s, x, 1.5, 0.5, i + 1, COL.teal);
  if (i < steps.length - 1) arrowRight(s, x + 0.65, 1.75, 1.45);
  txt(s, t, x, 2.2, 2.0, 0.95, { size: 16, name: `bước ${i + 1}` });
});
panel(s, MX, 3.35, CW, 1.0, COL.soft);
txt(s, [
  { text: "Nhãn: dòng của bản lỗi bị bản vá sửa hoặc xoá; thêm 80.000 hàm không có lỗi", options: { breakLine: true } },
  { text: "Đối chứng: chọn dòng dài nhất và chọn ngẫu nhiên, cũng áp dụng bước NMS" },
], MX + 0.3, 3.52, CW - 0.6, 0.7, { size: 15, color: COL.body, space: 6, name: "nhãn và đối chứng" });
source(s, "Mô hình cuối: eval_pv1_best, thử nghiệm 5a");
s.addNotes("Cửa sổ trượt khắc phục giới hạn 512 token. Mỗi dòng một điểm, là trung bình biểu diễn các token trong dòng; hàm mất mát BCE theo dòng; dữ liệu là tập huấn luyện của PrimeVul, nhãn tạo bằng difflib. NMS với bán kính 3 dòng giúp ba dòng gợi ý rơi vào ba vùng khác nhau; vì bản thân NMS đã làm tăng độ bao phủ, bước này cũng phải được áp dụng cho các phương pháp đối chứng.");

s = slide("03 Mức dòng", "03 · MỨC DÒNG", "Kết quả: đạt mục tiêu");
hbars(s, [
  ["ModernBERT (đồ án)", 56.3, COL.teal, "56,3%"],
  ["Chọn dòng dài nhất", 42.9, COL.gray, "42,9%"],
  ["Chọn ngẫu nhiên", 42.8, COL.gray, "42,8%"],
], { x: MX, y: 1.45, labelW: 2.3, barW: 2.7, rowH: 0.72, max: 60 });
txt(s, "Hunk±2 Top-3 trên 357 hàm PrimeVul", MX + 2.3, 3.65, 3.4, 0.25, { size: 12, color: COL.muted, name: "chú thích thanh" });
txt(s, "52,1%", 6.9, 1.45, 2.5, 0.6, { size: 34, bold: true, color: COL.teal, name: "số cặp tự thu thập" });
txt(s, "94 hàm của bộ cặp tự thu thập; đối chứng 36,2% và 39,7%", 6.9, 2.08, 2.5, 0.7, { size: 13, color: COL.body, name: "nhãn cặp tự thu thập" });
txt(s, "40,9%", 6.9, 2.9, 2.5, 0.6, { size: 34, bold: true, color: COL.teal, name: "số hàm dài" });
txt(s, "Exact Top-10 ở 132 hàm dài; LineVul theo cửa sổ trượt: 28,8%", 6.9, 3.53, 2.5, 0.7, { size: 13, color: COL.body, name: "nhãn hàm dài" });
bottomLine(s, "Hơn hai đối chứng khoảng 13 điểm, và giữ được trên dữ liệu chưa dùng để huấn luyện.");
source(s, "Nguồn: 5a nms_hunk_rescore.md (.json, nhóm C); 5j d0_report.md mục 5; exp2");
s.addNotes("Hunk±2 Top-3 tính trên hàm có dòng bị sửa. Mô hình nhỏ, chạy được trên máy phổ thông, không kém mô hình 7B tinh chỉnh LoRA ở mức dòng (56,3 so với 52,4, chưa có khoảng tin cậy). Với 132 hàm dài bị LineVul cắt mất dòng lỗi: hai đối chứng đạt 30,3% và 22,5%; lưu ý LineVul huấn luyện trên Big-Vul, còn mô hình này huấn luyện trên PrimeVul. Tính trên cả 148 cặp tự thu thập: 52,0% so với 37,2% và 40,8%. Hạn chế: nhóm bản vá chỉ thêm dòng khó hơn (46,4%), và ở nhóm này một quy tắc không cần học đạt 47,3%.");

// ==================================================================== 04 Mức hàm
pres.addSection({ title: "04 Mức hàm" });
s = slide("04 Mức hàm", "04 · MỨC HÀM", "Các hướng đã thử đều chưa đạt");
[["Điểm dòng làm điểm hàm (5a)", "Net +0,5"], ["Gợi ý dòng cho LLM 9B (5b)", "không hơn gợi ý ngẫu nhiên"],
 ["Probe, LoRA trên mô hình 7B (5e, 5f)", "Net từ +1 đến +7"], ["Phán đoán cục bộ quanh vị trí sửa (5k)", "không hơn TF-IDF"],
 ["Phân tích tĩnh làm bước lọc (5l)", "không hơn cảnh báo ngẫu nhiên"], ["Mô hình mã nguồn mở 27B (5m)", "không ổn định"]].forEach(([t, r], i) => {
  const y = 1.45 + i * 0.47;
  txt(s, t, MX, y, 5.2, 0.36, { size: 16, name: `hướng ${i}` });
  txt(s, r, 5.9, y, 3.5, 0.36, { size: 16, color: COL.muted, align: "right", name: `kết quả ${i}` });
  hline(s, MX, y + 0.41, CW);
});
bottomLine(s, "Ngưỡng đạt Net ≥ +14 đặt trước khi chạy; không đạt thì dừng hướng đó.", COL.amber);
source(s, "Nguồn: docs/THU_NGHIEM.md");
s.addNotes("Tổng cộng hơn mười hướng tiếp cận. Từ thử nghiệm 5e trở đi, mỗi hướng đều có ngưỡng đạt và điều kiện dừng viết trước khi chạy; không đạt thì dừng, không thử thêm biến thể.");

s = slide("04 Mức hàm", "04 · MỨC HÀM", "So sánh trên 45 cặp mới");
hbars(s, [
  ["Quy tắc độ dài", 2.2, COL.gray, "+2,2"],
  ["Phân tích tĩnh", 0.0, COL.gray, "0,0"],
  ["ModernBERT (5a)", -2.2, COL.amber, "−2,2"],
  ["Probe 7B (5e)", 6.7, COL.amber, "+6,7"],
  ["LoRA 7B (5f)", 2.2, COL.amber, "+2,2"],
  ["27B hỏi trực tiếp", 6.7, COL.amber, "+6,7"],
  ["27B có suy luận, lần 1", 33.3, COL.amber, "+33,3"],
  ["27B có suy luận, lần 2", 15.6, COL.amber, "+15,6"],
], { x: MX, y: 1.4, labelW: 2.6, barW: 3.0, rowH: 0.37, min: -5, max: 35, valueSize: 14 });
txt(s, "Net@med (%) trên 45 cặp e7_post", MX + 2.6, 4.45, 3.6, 0.25, { size: 12, color: COL.muted, name: "chú thích thanh" });
panel(s, 7.1, 1.45, 2.3, 2.9, COL.amberSoft);
txt(s, "LLM MẠNH", 7.3, 1.62, 1.9, 0.26, { size: 12, bold: true, color: COL.amber, cs: 1.5 });
txt(s, "+37,8 … +44,4", 7.3, 1.95, 2.0, 0.5, { size: 22, bold: true, color: COL.amber, name: "số LLM mạnh" });
txt(s, "Net theo câu trả lời có/không trên cùng các cặp; không chạy được trên máy 15–20 GB", 7.3, 2.55, 1.95, 1.6, { size: 13, color: COL.body, name: "nhãn LLM mạnh" });
source(s, "Nguồn: 5h post148_report.md; 5l e0_report.md; 5m e1_report");
s.addNotes("Khoảng cách lớn giữa các mô hình chạy được trên máy phổ thông và LLM mạnh. Các mô hình của đồ án đạt từ −2,2 đến +6,7, trừ một lần chạy 27B có suy luận đạt +33,3. Slide sau kiểm tra lại kết quả này.");

s = slide("04 Mức hàm", "04 · MỨC HÀM", "Mô hình 27B: kết quả +33,3 không lặp lại");
[["+33,3", "lần chạy 1 trên 45 cặp; khoảng tin cậy [+20,0; +46,7]", COL.amber], ["+15,6", "lần chạy 2, cùng 45 cặp, seed khác; cùng thứ tự ở 28/45 cặp", COL.muted], ["+2,1", "145 cặp mới khác; xếp đúng cặp 49,3%", COL.muted]].forEach(([big, label, color], i) => {
  const x = MX + i * 3.0;
  stat(s, x, 1.5, 2.3, big, label, color);
  if (i < 2) arrowRight(s, x + 2.35, 1.95, 0.5);
});
bottomLine(s, "Nhờ yêu cầu chạy lặp lại, +33,3 không bị báo cáo nhầm là đạt.");
source(s, "Nguồn: 5m results/e1_report");
s.addNotes("Qwen3.8-27B lượng tử hoá 4-bit, không huấn luyện thêm, hỏi có suy luận, Net@med. Bài học về cỡ mẫu: với 45 cặp, khoảng tin cậy rộng tới 27 điểm, và một lần lấy mẫu may mắn có thể trông như một kết quả chắc chắn.");

// ==================================================================== 05 Điểm nghẽn
pres.addSection({ title: "05 Điểm nghẽn" });
s = slide("05 Điểm nghẽn", "05 · ĐIỂM NGHẼN", "Thiếu phiên bản để so sánh");
panel(s, MX, 1.45, 4.25, 2.75, COL.soft);
txt(s, "CHỈ XEM MỘT HÀM", MX + 0.3, 1.65, 3.7, 0.26, { size: 12, bold: true, color: COL.muted, cs: 1.5 });
txt(s, "49,3%", MX + 0.3, 2.0, 3.7, 0.95, { size: 54, bold: true, color: COL.muted, name: "số một hàm" });
txt(s, "cặp xếp đúng khi chấm từng hàm riêng lẻ (145 cặp mới; 50% là đoán)", MX + 0.3, 3.05, 3.7, 0.95, { size: 15, color: COL.body, name: "nhãn một hàm" });
panel(s, 5.15, 1.45, 4.25, 2.75, COL.amberSoft);
txt(s, "XEM CẢ HAI PHIÊN BẢN", 5.45, 1.65, 3.7, 0.26, { size: 12, bold: true, color: COL.amber, cs: 1.5 });
txt(s, "95,8%", 5.45, 2.0, 3.7, 0.95, { size: 54, bold: true, color: COL.amber, name: "số hai phiên bản" });
txt(s, "chỉ ra đúng bản lỗi trên 190 cặp (quy tắc độ dài 87,9%); 90,0% khi bản đã vá ngắn hơn", 5.45, 3.05, 3.7, 0.95, { size: 15, color: COL.body, name: "nhãn hai phiên bản" });
bottomLine(s, "Có hai bức tranh thì dễ tìm điểm khác; chỉ có một bức thì khó biết có vẽ sai không.");
source(s, "Nguồn: 5n e3_report.md; 5m e1_report/ext/report.md; so_sanh_huong_moi/phan_tich.md");
s.addNotes("Cùng một mô hình 27B. Số 95,8% là của cách hỏi có suy luận (mỗi cặp hỏi một thứ tự, cân bằng giữa hai thứ tự); cách hỏi trực tiếp theo cả hai thứ tự đạt 92,9%, và 85,0% ở các cặp có bản đã vá ngắn hơn. Ở 20 cặp có bản đã vá ngắn hơn, quy tắc độ dài đạt 0%. Đây chỉ là giới hạn trên, vì khi sử dụng thực tế không có bản đã vá. Nhiễu chỉ chiếm khoảng 20% phương sai, nên nguyên nhân là mô hình thiếu khả năng tự tìm ra phần còn thiếu, không phải do may rủi.");

s = slide("05 Điểm nghẽn", "05 · ĐIỂM NGHẼN", "Mô hình nhận ra bản đã vá nhờ đâu?");
[["92,9%", "Mã gốc", COL.teal], ["83,4%", "Đổi tên do dự án đặt", COL.teal], ["71,1%", "Bỏ thêm chú thích, chuỗi", COL.amber], ["70,5%", "Đổi cả tên thư viện", COL.amber]].forEach(([big, label, color], i) => {
  const x = MX + i * 2.25;
  txt(s, big, x, 1.55, 1.9, 0.7, { size: 38, bold: true, color, name: `mức ${i}` });
  txt(s, label, x, 2.32, 1.8, 0.6, { size: 14, color: COL.body, name: `tên mức ${i}` });
  if (i < 3) arrowRight(s, x + 1.65, 1.9, 0.45);
});
txt(s, [
  { text: "Khoảng một nửa khả năng nhận ra đến từ chữ: tên gọi, chú thích, chuỗi ký tự.", options: { breakLine: true } },
  { text: "Khi chỉ còn cấu trúc, mô hình thua quy tắc độ dài (85,8%)." },
], MX, 3.4, CW, 0.85, { size: 16, space: 6, name: "kết luận đổi tên" });
source(s, "Nguồn: 5p results/e5_report/e5_report.md (190 cặp, hỏi trực tiếp, một lần chạy)");
s.addNotes("Thử nghiệm 5p, thử nghiệm cuối cùng của đồ án: lần lượt đổi tên do dự án đặt thành tên vô nghĩa, bỏ chú thích và chuỗi, rồi đổi cả tên hàm thư viện; hai phiên bản của một cặp dùng chung bảng đổi tên. Khi chỉ còn cấu trúc, mô hình ngang quy tắc “bản có ít phép kiểm hơn là bản lỗi” (74,2%). Ngay trên mã gốc, cách hỏi trực tiếp chưa tách được khỏi quy tắc độ dài (hiệu +5,0, khoảng tin cậy chứa 0); bằng chứng mô hình không chỉ đếm độ dài vẫn là 20 cặp có bản đã vá ngắn hơn, nơi mô hình còn 80–85% sau khi đổi tên, nhưng mẫu này quá nhỏ.");

s = slide("05 Điểm nghẽn", "05 · CÁCH HỎI MỚI", "Đổi cách hỏi: “hãy sửa lỗ hổng nếu có”");
const gb = { x: MX, y: 1.72, labelW: 2.5, barW: 4.6, rowH: 0.55, max: 16, inside: true };
hbars(s, [
  ["Quy tắc độ dài", 2.1, COL.gray, "+2,1"],
  ["Hỏi trực tiếp", 2.1, COL.gray, "+2,1"],
  ["Hỏi có suy luận", 2.1, COL.gray, "+2,1"],
  ["Tự sửa rồi so sánh", 11.7, COL.amber, "+11,7"],
], gb);
const gx = gb.x + gb.labelW + (gb.barW * 14) / gb.max;
vline(s, gx, gb.y - 0.05, gb.rowH * 4 + 0.1, COL.ink, true);
txt(s, "ngưỡng đạt +14", gx - 0.8, gb.y - 0.36, 1.6, 0.25, { size: 12, bold: true, color: COL.ink, align: "center", name: "nhãn ngưỡng" });
txt(s, "Net@med (%), cùng mô hình 27B, 145 cặp mới", MX + gb.labelW, gb.y + gb.rowH * 4 + 0.1, 4.0, 0.25, { size: 12, color: COL.muted, name: "chú thích thanh" });
bottomLine(s, "Tín hiệu đầu tiên ở mức hàm giữ được trên dữ liệu mới, nhưng chưa đạt ngưỡng +14.");
source(s, "Nguồn: 5m e1_report/ext/report.md; 5o e4_report (e7_post_ext145.md, e4_summary.json)");
s.addNotes("Thử nghiệm 5o. Mô hình chỉ được xem một hàm và được yêu cầu viết lại với thay đổi nhỏ nhất để sửa lỗ hổng, hoặc giữ nguyên nếu không có lỗ hổng. Net@med +11,7, khoảng tin cậy [+4,8; +18,6], trên 145 cặp mới giữ riêng để kiểm tra; +17,4 trên 190 cặp. Bỏ bước so sánh, Net không đổi. Bỏ 65 cặp FFmpeg: +15,0 (hỏi có suy luận: +10,0).");

s = slide("05 Điểm nghẽn", "05 · CÁCH HỎI MỚI", "Điểm số đến từ quyết định có sửa hay không");
stat(s, MX, 1.5, 2.8, "41,6%", "bản lỗi được mô hình sửa", COL.teal, 48, 0.7);
stat(s, 3.6, 1.5, 2.8, "24,2%", "bản đã vá vẫn bị sửa (báo nhầm)", COL.amber, 48, 0.7);
stat(s, 6.6, 1.5, 2.8, "62,0%", "bản lỗi bị sửa có vị trí sửa gần vùng sửa thật (chưa có đối chứng)", COL.muted, 48, 0.7);
txt(s, [
  { text: "Bộ so sánh gần như luôn chọn bản tự sửa (97,5% với bản lỗi, 97,8% với bản đã vá).", options: { breakLine: true } },
  { text: "Vì vậy Net@med = 41,6 − 24,2 ≈ +17,4 trên 190 cặp: giảm sửa nhầm là hướng cải thiện chính." },
], MX, 3.5, CW, 0.85, { size: 15, space: 6, color: COL.body, name: "giải thích tỉ lệ sửa" });
source(s, "Nguồn: 5o README mục “Kết quả chính”");
s.addNotes("Ban đầu, đồ án dự kiến bước so sánh hàm gốc với bản sửa sẽ tạo ra khả năng phân biệt. Tuy nhiên, kiểm tra bổ sung cho thấy bộ so sánh hỏi trực tiếp gần như luôn cho rằng bản tự sửa an toàn hơn, dù chính bộ so sánh này đạt 92,9% khi so với bản đã vá thật. Vì vậy, toàn bộ khả năng phân biệt đến từ việc mô hình chọn sửa hay giữ nguyên. Net@med đúng bằng hiệu của hai tỉ lệ sửa; đây là đẳng thức, không phải ước lượng. Nếu chỉ một tỉ lệ thay đổi (giả định, chưa kiểm chứng): giảm sửa nhầm còn 10% thì khoảng +32; tăng sửa bản lỗi lên 60% thì khoảng +36.");

// ==================================================================== 06 Kết quả và kết luận
pres.addSection({ title: "06 Kết quả và kết luận" });
s = slide("06 Kết quả và kết luận", "06 · KẾT QUẢ", "Kết quả cuối cùng của hai bài toán");
panel(s, MX, 1.45, 4.25, 2.75, COL.tealSoft);
txt(s, "MỨC DÒNG · ĐẠT", MX + 0.3, 1.65, 3.7, 0.26, { size: 12, bold: true, color: COL.teal, cs: 1.5 });
txt(s, "56,3%", MX + 0.3, 2.0, 3.7, 0.95, { size: 54, bold: true, color: COL.teal, name: "số mức dòng" });
txt(s, "Hunk±2 Top-3, so với 42,9% và 42,8% của hai đối chứng; ModernBERT-base, cửa sổ trượt, NMS", MX + 0.3, 3.05, 3.7, 0.95, { size: 15, color: COL.body, name: "nhãn mức dòng" });
panel(s, 5.15, 1.45, 4.25, 2.75, COL.amberSoft);
txt(s, "MỨC HÀM · CHƯA ĐẠT", 5.45, 1.65, 3.7, 0.26, { size: 12, bold: true, color: COL.amber, cs: 1.5 });
txt(s, "+11,7", 5.45, 2.0, 3.7, 0.95, { size: 54, bold: true, color: COL.amber, name: "số mức hàm" });
txt(s, "Net@med trên 145 cặp mới, ngưỡng đạt là +14; Qwen3.8-27B 4-bit, tự sửa rồi so sánh", 5.45, 3.05, 3.7, 0.95, { size: 15, color: COL.body, name: "nhãn mức hàm" });
bottomLine(s, "Khi có bản đã vá để so sánh: 92,9–95,8% chỉ ra đúng bản lỗi, nhưng đó chỉ là giới hạn trên.", COL.muted);
s.addNotes("Nguồn: 5a, 5j, 5n, 5o. Mức dòng còn đạt 52,1% so với 36,2% và 39,7% trên bộ cặp tự thu thập. Mức hàm: 190 cặp cho +17,4; với điều kiện chỉ dùng thân hàm và máy 15–20 GB, kết luận đã được chốt ngày 12/12/2026 là chưa giải quyết được. Dòng giới hạn trên chỉ cho biết mô hình có khả năng nhận ra bản đã vá (quy tắc độ dài 87,9%); khi sử dụng thực tế không có bản đã vá.");

s = slide("06 Kết quả và kết luận", "06 · KẾT QUẢ", "Quy trình đề xuất: kết hợp hai khâu");
[["Hàm C/C++, chỉ mã nguồn", COL.muted], ["27B: sửa lỗ hổng nếu có", COL.amber], ["Có sửa thì hàm đáng nghi", COL.amber],
 ["ModernBERT chỉ ra 3 dòng", COL.teal], ["Người kiểm tra xem 3 vùng", COL.muted]].forEach(([t, color], i) => {
  const x = MX + i * 1.82;
  circleNum(s, x, 1.5, 0.5, i + 1, color);
  if (i < 4) arrowRight(s, x + 0.62, 1.75, 1.08);
  txt(s, t, x, 2.2, 1.65, 0.85, { size: 15, name: `khâu ${i + 1}` });
});
txt(s, [
  { text: "Khâu mức hàm: +11,7 trên 145 cặp mới (chưa kết luận)", options: { color: COL.amber, bold: true, breakLine: true } },
  { text: "Khâu mức dòng: 56,3% trên PrimeVul, 52,1% trên cặp tự thu thập", options: { color: COL.teal, bold: true } },
], MX, 3.3, CW, 0.75, { size: 16, space: 6, name: "kết quả từng khâu" });
bottomLine(s, "Hai khâu được đánh giá riêng; toàn bộ chuỗi kết hợp chưa được đánh giá.", COL.muted);
s.addNotes("Đây là cách sử dụng đề xuất cho hai kết quả; việc dùng trực tiếp quyết định sửa mới là đề xuất, chưa được thử riêng. Hàm mô hình 27B chọn sửa được xếp lên đầu danh sách kiểm tra, hàm giữ nguyên xếp cuối. Bản sửa của mô hình 27B có thể đóng vai trò gợi ý vị trí (62,0% số bản lỗi bị sửa có vị trí sửa gần vùng sửa thật), nhưng chưa có đối chứng với cách sửa ngẫu nhiên. Vì toàn bộ chuỗi chưa được đánh giá nên không nêu con số chung.");

s = slide("06 Kết quả và kết luận", "06 · KẾT LUẬN", "Kết luận");
[[MX, COL.tealSoft, COL.teal, "ĐÃ ĐẠT", ["Định vị dòng hơn đối chứng khoảng 13 điểm", "Giữ được trên dữ liệu chưa dùng để học", "Bộ quy tắc đo: đối chứng độ dài, cặp vá sau mốc, ngưỡng đặt trước"]],
 [3.625, COL.amberSoft, COL.amber, "CHƯA ĐẠT", ["Mức hàm +11,7, dưới ngưỡng +14", "Nhận ra bản đã vá khi so sánh, nhưng không tự tìm ra lỗi", "Một nửa khả năng nhận ra dựa vào tên gọi, chú thích"]],
 [6.65, COL.soft, COL.muted, "HƯỚNG TIẾP THEO", ["Dùng trực tiếp quyết định có sửa", "Giảm tỉ lệ sửa nhầm (24,2%)", "Thu thêm cặp vá sau mốc"]]].forEach(([x, fill, color, head, items]) => {
  panel(s, x, 1.45, 2.75, 3.1, fill);
  txt(s, head, x + 0.22, 1.62, 2.3, 0.26, { size: 12, bold: true, color, cs: 1.5, name: `đầu ${head}` });
  txt(s, items.map((t, i) => ({ text: t, options: { breakLine: i < items.length - 1 } })), x + 0.22, 2.0, 2.33, 2.4, { size: 14, space: 10, color: COL.ink, name: `ý ${head}` });
});
s.addNotes("Từ LineVul, đồ án tìm ra bảy vấn đề và điều chỉnh cách học, cách đánh giá tương ứng. Phương pháp đánh giá là đóng góp xuyên suốt. Thử nghiệm cuối cùng (5p) cho thấy khoảng một nửa khả năng nhận ra bản đã vá dựa vào tên gọi và chú thích. Ngày 12/12/2026 đã chốt kết luận cho hướng dùng mô hình 27B: mức hàm chưa giải quyết được trong điều kiện của đồ án. Các hướng tiếp theo là đề xuất nếu đề tài được tiếp tục.");

s = pres.addSlide({ masterName: "BIA", sectionTitle: "06 Kết quả và kết luận" });
txt(s, "Cảm ơn thầy và các bạn đã lắng nghe", MX, 1.6, 6.2, 1.3, { size: 34, bold: true, name: "lời cảm ơn" });
txt(s, "Hỏi đáp", MX, 3.0, 6.0, 0.45, { size: 20, color: COL.teal, name: "hỏi đáp" });
codeMotif(s, 7.1, 1.3, 4);
txt(s, "Mã nguồn, báo cáo và checkpoint: github.com/phattnt/IE105", MX, 4.6, CW, 0.3, { size: 13, color: COL.muted, name: "liên kết repo" });
s.addNotes("Các slide phụ lục phía sau dùng khi trả lời câu hỏi về thuật ngữ và cách chạy lại mã.");

// ==================================================================== Phụ lục
pres.addSection({ title: "Phụ lục" });
s = slide("Phụ lục", "PHỤ LỤC", "Thuật ngữ chính");
[["Net", "% cặp đúng ở cả hai phiên bản − % cặp sai ngược; 0 là đoán"],
 ["Net@med", "Net khi lấy trung vị điểm số làm ngưỡng (báo lỗi 50% số hàm)"],
 ["Hunk±2 Top-3", "có ít nhất 1 trong 3 dòng gợi ý cách dòng bị sửa ≤ 2 dòng"],
 ["NMS", "chọn một dòng thì bỏ các dòng lân cận, để gợi ý trải ra nhiều vùng"],
 ["Cặp mới", "cặp vá sau mốc giới hạn kiến thức, mô hình chưa thể thấy bản vá"],
 ["Lối tắt độ dài", "đoán đúng nhờ bản đã vá thường dài hơn bản lỗi"],
 ["Đối chứng", "cách làm đơn giản, xử lý theo cùng quy trình với mô hình"],
 ["Ngưỡng đạt", "đặt trước khi chạy; giữa ngưỡng và điều kiện dừng là chưa kết luận"]].forEach(([t, d], i) => {
  const y = 1.4 + i * 0.42;
  txt(s, t, MX, y, 1.9, 0.34, { size: 14, bold: true, color: COL.teal, name: `thuật ngữ ${i}` });
  txt(s, d, 2.6, y, 6.8, 0.34, { size: 14, color: COL.body, name: `giải thích ${i}` });
  if (i < 7) hline(s, MX, y + 0.38, CW);
});
source(s, "Bảng đầy đủ: phần đầu báo cáo Word và docs/BO_DO.md");
s.addNotes("Dùng slide này khi trả lời câu hỏi về chỉ số. Net là chỉ số chính ở mức hàm; Hunk±2 Top-3 là chỉ số chính ở mức dòng. Ngưỡng đạt và điều kiện dừng được ấn định trước khi chạy; kết quả nằm giữa hai mức này thì ghi là chưa kết luận.");

s = slide("Phụ lục", "PHỤ LỤC", "Mã nguồn và cách chạy lại");
txt(s, "KHÂU", MX, 1.4, 2.4, 0.22, { size: 11, bold: true, color: COL.muted, cs: 1.5 });
txt(s, "SCRIPT TRONG experiments/exp5_line_labels/", 3.1, 1.4, 4.2, 0.22, { size: 11, bold: true, color: COL.muted, cs: 1.5 });
txt(s, "NƠI CHẠY", 7.5, 1.4, 1.9, 0.22, { size: 11, bold: true, color: COL.muted, cs: 1.5 });
[["Tạo nhãn theo dòng", "prepare_primevul_lines.py (preset prep_pv_b80k)", "Colab"],
 ["Huấn luyện định vị dòng", "train_lines.py (preset pv1)", "Colab GPU"],
 ["Đánh giá định vị dòng", "eval_ckpt.py, score_extra_pairs_lines.py, audit_d0_local.py", "Colab, máy cá nhân"],
 ["Mức hàm: tự sửa rồi so sánh", "build_e4_inputs.py → run_e4_repair.py → score_e4.py", "Colab L4"],
 ["Chấm điểm trên cặp mới", "score_post148.py", "Máy cá nhân"]].forEach(([k, sc, w], i) => {
  const y = 1.75 + i * 0.56;
  hline(s, MX, y - 0.06, CW);
  txt(s, k, MX, y, 2.4, 0.5, { size: 14, bold: true, name: `khâu mã ${i}` });
  txt(s, sc, 3.1, y, 4.2, 0.5, { size: 14, color: COL.body, name: `script ${i}` });
  txt(s, w, 7.5, y, 1.9, 0.5, { size: 14, color: COL.muted, name: `nơi chạy ${i}` });
});
source(s, "Checkpoint và bộ cặp tự thu thập: GitHub Release v1.0-nop-bai, tải bằng tai_tai_nguyen.py. Hướng dẫn: docs/TRIEN_KHAI.md");
s.addNotes("Mô hình định vị dòng: checkpoint phát hành tại https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai, tải về data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt bằng python experiments/exp5_line_labels/tai_tai_nguyen.py. Mức hàm không có trọng số riêng, dùng nguyên Qwen3.8-27B 4-bit. Dữ liệu gốc PrimeVul được colab/vm.py tự tải từ thư mục Drive của bản phát hành gốc; bộ cặp tự thu thập nằm trong gói dữ liệu của Release.");

(async () => {
  const out = path.join(__dirname, "IE105_trinh_bay.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
