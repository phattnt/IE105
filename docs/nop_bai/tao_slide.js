// Slide trình bày IE105. Mọi số chép từ file kết quả trong repo (cùng nguồn với tao_bao_cao.js; xem docs/DINH_HUONG.md).
// Không sửa tay file .pptx: sửa script này rồi chạy lại.
//   NODE_PATH=<node_modules có pptxgenjs 4.x> SKILL=<thư mục skill pptx> node docs/nop_bai/tao_slide.js
// SKILL (thư mục có scripts/apply_theme.js) là tuỳ chọn: thiếu thì vẫn ra file, nhưng màu theme là bảng màu mặc định của Office.
const path = require("path");
const pptxgen = require("pptxgenjs");
const applyTheme = process.env.SKILL
  ? require(path.join(process.env.SKILL, "scripts", "apply_theme.js")).applyTheme
  : async () => console.warn("SKILL chưa đặt: bỏ qua bước ghi màu theme");

const THEME = {
  name: "IE105",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2937", lt1: "FFFFFF", dk2: "17324D", lt2: "EEF3F8",
    accent1: "1F6FB2", accent2: "C2410C", accent3: "9AA3AD", accent4: "0F766E", accent5: "6B7280", accent6: "DCE6F0",
    hlink: "1F6FB2", folHlink: "6D28D9",
  },
};
// Xanh = mức dòng / mô hình của đồ án; cam = mức hàm / phát hiện quan trọng; xám = đối chứng, hướng đã đóng.
const HEX = { blue: "1F6FB2", orange: "C2410C", gray: "9AA3AD", ink: "1F2937", grid: "E5E7EB", muted: "6B7280",
  lblue: "E3EDF7", lorange: "FBEAE2", lgray: "F1F3F5", line: "9CA3AF" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "IE105 – Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn";
pres.author = "Trần Nguyễn Thuận Phát, Nguyễn Nhân Tiến Phát, Trịnh Tấn Phát, Lê Trọng Phát";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK", background: { color: THEME.colors.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.2, w: 8.8, h: 1.4, fontSize: 36, bold: true, color: C.background1, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.8, w: 8.8, h: 2.5, fontSize: 17, color: "DCE6F0", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.75, fontSize: 28, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.25, w: 0.5, h: 0.3, fontSize: 10, color: "6B7280" },
});

let nObj = 0;
const oname = (s) => `${s} ${++nObj}`;
function card(slide, x, y, w, h, title, text, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: opts.fill || "EEF3F8" }, line: { color: opts.fill || "EEF3F8" }, objectName: oname(`thẻ ${title}`) });
  slide.addText([
    { text: title, options: { bold: true, fontSize: opts.tsize || 16, color: opts.tcolor || HEX.blue, breakLine: true } },
    { text, options: { fontSize: opts.size || 14, color: HEX.ink } },
  ], { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: h - 0.2, valign: "top", isTextBox: true, paraSpaceAfter: 4, objectName: oname(`chữ ${title}`) });
}
function stat(slide, x, y, w, big, label, color, size = 44) {
  slide.addText(big, { x, y, w, h: 0.9, fontSize: size, bold: true, color: color || HEX.blue, isTextBox: true, margin: 0, fontFace: "Cambria", objectName: oname(`số ${big}`) });
  slide.addText(label, { x, y: y + 0.9, w, h: 0.8, fontSize: 14, color: HEX.ink, valign: "top", isTextBox: true, margin: 0, objectName: oname(`nhãn ${big}`) });
}
function box(slide, x, y, w, h, text, fill, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill },
    line: { color: opts.edge || fill, width: opts.edge ? 1.5 : 0.75 }, objectName: oname(`hộp ${text.split("\n")[0]}`) });
  slide.addText(text, { x: x + 0.05, y, w: w - 0.1, h, fontSize: opts.size || 13, color: HEX.ink, bold: !!opts.bold, align: "center", valign: "middle", isTextBox: true, margin: 2, objectName: oname(`chữ hộp ${text.split("\n")[0]}`) });
}
function arrow(slide, x1, y1, x2, y2) {
  const o = { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    line: { color: HEX.line, width: 1.5, endArrowType: "triangle" }, objectName: oname("mũi tên") };
  if (x2 < x1) o.flipH = true;
  if (y2 < y1) o.flipV = true;
  slide.addShape(pres.shapes.LINE, o);
}
function note(slide, text, y = 4.95) {
  slide.addText(text, { x: 0.5, y, w: 8.6, h: 0.35, fontSize: 11, italic: true, color: HEX.muted, isTextBox: true, margin: 0, objectName: oname("nguồn") });
}
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  catAxisLabelColor: "374151", valAxisLabelColor: "6B7280", dataLabelColor: "1F2937", catAxisLabelFontSize: 11, valAxisLabelFontSize: 10, dataLabelFontSize: 11 };
const cell = (text, o = {}) => ({ text, options: { fontSize: 13, color: HEX.ink, valign: "middle", margin: [3, 6, 3, 6], ...o } });
const head = (text) => cell(text, { bold: true, fill: { color: "E8EEF5" } });

// ==================================================================== Mở đầu
pres.addSection({ title: "Mở đầu" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Mở đầu" });
s.addText("Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn", { placeholder: "title" });
s.addText("Từ LineVul đến hai bài toán tách biệt: định vị dòng lỗi và phát hiện hàm có lỗ hổng\nNhập môn bảo đảm và an ninh thông tin – IE105.R12 · Giảng viên: Nguyễn Tấn Cầm\nNhóm: Trần Nguyễn Thuận Phát, Nguyễn Nhân Tiến Phát, Trịnh Tấn Phát, Lê Trọng Phát\nKhoa Khoa học và Kỹ thuật Thông tin, Trường Đại học Công nghệ Thông tin · 12/12/2026", { placeholder: "body" });
s.addNotes("Đề tài được thầy giao là LineVul. Bài trình bày gồm các phần: tìm hiểu và tái hiện LineVul, các vấn đề phát hiện được, lý do tách bài toán thành hai phần, kết quả ở mức dòng (đạt), các hướng tiếp cận ở mức hàm (phần lớn cho kết quả âm), điểm nghẽn tìm được và kết quả cuối cùng.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mở đầu" });
s.addText("Đề tài: LineVul", { placeholder: "title" });
box(s, 0.5, 1.35, 1.8, 1.2, "Hàm C/C++\n(cắt ở 512 token)", HEX.lgray);
box(s, 2.8, 1.35, 2.6, 1.2, "CodeBERT phân loại hàm\n(nhãn 0/1, Big-Vul)", HEX.lgray, { edge: HEX.gray });
box(s, 5.9, 1.2, 2.2, 0.6, "Có lỗi / không", HEX.lgray);
box(s, 5.9, 2.1, 2.2, 0.6, "Điểm dòng = trọng số chú ý", HEX.lgray);
arrow(s, 2.3, 1.95, 2.8, 1.95);
arrow(s, 5.4, 1.75, 5.9, 1.5);
arrow(s, 5.4, 2.15, 5.9, 2.4);
s.addText("Fu và Tantithamthavorn, MSR 2022. Không có nhãn theo dòng: điểm của từng dòng lấy từ trọng số chú ý của bộ phân loại hàm.",
  { x: 0.5, y: 2.75, w: 9.0, h: 0.45, fontSize: 12, italic: true, color: HEX.muted, isTextBox: true, margin: 0 });
card(s, 0.5, 3.35, 4.3, 1.55, "Câu hỏi 1 – mức hàm", "Hàm này có lỗ hổng hay không?", { fill: HEX.lorange, tcolor: HEX.orange });
card(s, 5.2, 3.35, 4.3, 1.55, "Câu hỏi 2 – mức dòng", "Nếu có, người kiểm tra nên xem dòng nào trước?", { fill: HEX.lblue });
s.addNotes("LineVul đảm nhận cả hai nhiệm vụ bằng một mô hình. Đồ án kế thừa hai câu hỏi này nhưng kiểm chứng lại mọi giả định: mô hình có đọc được toàn bộ hàm không, chỉ số có đo đúng không, và điểm theo dòng có nhất thiết phải gắn với kết quả phân loại hàm hay không.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mở đầu" });
s.addText("Điều kiện, dữ liệu và cách đánh giá", { placeholder: "title" });
card(s, 0.5, 1.2, 2.85, 1.85, "Chỉ dùng mã nguồn", "Khi suy luận chỉ thấy thân hàm: không thông điệp commit, không CVE, không bản vá. Máy 15–20 GB VRAM.", { fill: HEX.lorange, tcolor: HEX.orange });
card(s, 3.575, 1.2, 2.85, 1.85, "PrimeVul, SecVulEval", "564 cặp kiểm thử (bản lỗi, bản đã vá); 25.911 hàm kiểm thử. SecVulEval dùng để đối chiếu nhãn dòng.");
card(s, 6.65, 1.2, 2.85, 1.85, "Cặp mới (tự thu thập)", "Vá sau mốc giới hạn kiến thức 06/2026: 90 cặp + 145 cặp bổ sung, để phân biệt “tự phát hiện” với “nhớ lại”.");
s.addText([
  { text: "Net", options: { bold: true, color: HEX.orange } },
  { text: " = % cặp đúng ở cả hai phiên bản − % cặp sai ngược (0 = tung đồng xu). Ngưỡng đạt mức hàm: Net ≥ +14.", options: { breakLine: true } },
  { text: "Hunk±2 Top-3", options: { bold: true, color: HEX.blue } },
  { text: " = trong 3 dòng gợi ý có ít nhất một dòng cách dòng bị sửa ≤ 2 dòng.", options: { breakLine: true } },
  { text: "Luôn có đối chứng độ dài và đối chứng ngẫu nhiên, xử lý theo cùng quy trình với mô hình; ngưỡng đạt và điều kiện dừng được đặt trước khi chạy.", options: {} },
], { x: 0.5, y: 3.3, w: 9.0, h: 1.6, fontSize: 15, color: HEX.ink, isTextBox: true, paraSpaceAfter: 6, valign: "top" });
s.addNotes("Bộ cặp mới do đồ án tự xây dựng: các cặp được vá sau mốc giới hạn kiến thức của mô hình, nên mô hình chưa thể thấy bản vá khi tiền huấn luyện.");

// ==================================================================== Vấn đề
pres.addSection({ title: "Vấn đề phát hiện được" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vấn đề phát hiện được" });
s.addText("Tái hiện LineVul trên PrimeVul", { placeholder: "title" });
stat(s, 0.5, 1.4, 2.8, "43,4%", "dòng lỗi nằm trong 512 token đầu mà LineVul đọc được", HEX.orange);
stat(s, 3.6, 1.4, 2.8, "7 / 6", "cặp đúng cả hai phiên bản / cặp sai ngược, trên 564 cặp kiểm thử", HEX.orange);
stat(s, 6.7, 1.4, 2.8, "0,0%", "Exact Top-10 ở 132 hàm dài bị cắt mất toàn bộ dòng lỗi", HEX.orange);
s.addText("Dùng checkpoint LineVul gốc (huấn luyện trên Big-Vul), không huấn luyện lại: phần lớn hàm dài bị cắt, và ở mức hàm kết quả gần như tung đồng xu (ROC-AUC trên toàn tập 0,73).", { x: 0.5, y: 3.7, w: 9.0, h: 0.9, fontSize: 15, color: HEX.ink, isTextBox: true });
note(s, "Nguồn: exp1, experiments/RESULTS.md");
s.addNotes("exp1. Nhóm C gồm các hàm dài mà 512 token đầu không chứa dòng lỗi nào, nên LineVul không thể chỉ ra đúng. Đây là lý do đầu tiên để chuyển sang cửa sổ trượt.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vấn đề phát hiện được" });
s.addText("Bảy vấn đề và thay đổi tương ứng", { placeholder: "title" });
const probs = [
  ["V1", "Giới hạn 512 token", "Chỉ 43,4% dòng lỗi nằm trong 512 token đầu"],
  ["V2", "Không khái quát hoá sang dữ liệu mới", "Huấn luyện trên Big-Vul: 7 cặp đúng, 6 cặp sai ngược / 564"],
  ["V3", "Lối tắt độ dài", "Bản đã vá dài hơn ở 86,97% cặp; đếm ký tự đạt ROC-AUC 0,8121"],
  ["V4", "Chỉ số toàn tập dễ gây hiểu nhầm", "VD-S chọn ngưỡng trên tập kiểm thử; ROC-AUC, F1 bị độ dài chi phối"],
  ["V5", "Mô hình nhớ bản vá", "LLM mạnh trên cặp Linux: +75,6 (trước mốc), +6,7…+20,0 (sau mốc)"],
  ["V6", "Rò rỉ dữ liệu", "SecVulEval trùng 481/1.128 hàm; OpenVul rò rỉ 168/564 cặp"],
  ["V7", "Thiếu nhãn theo dòng", "37% hàm lỗi PrimeVul có bản vá chỉ thêm dòng"],
];
probs.forEach(([k, t, d], i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.5 + col * 4.6, y = 1.2 + row * 0.95;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 4.4, h: 0.82, rectRadius: 0.08, fill: { color: HEX.lgray }, line: { color: HEX.lgray }, objectName: oname(`vấn đề ${k}`) });
  s.addShape(pres.shapes.OVAL, { x: x + 0.13, y: y + 0.16, w: 0.5, h: 0.5, fill: { color: HEX.orange }, line: { color: HEX.orange }, objectName: oname(`dấu ${k}`) });
  s.addText(k, { x: x + 0.13, y: y + 0.16, w: 0.5, h: 0.5, fontSize: 13, bold: true, color: "FFFFFF", align: "center", valign: "middle", isTextBox: true, margin: 0 });
  s.addText([{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: d, options: { fontSize: 12, color: "4B5563" } }],
    { x: x + 0.78, y: y + 0.05, w: 3.55, h: 0.72, color: HEX.ink, valign: "middle", isTextBox: true, margin: 0 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: 4.05, w: 4.4, h: 0.82, rectRadius: 0.08, fill: { color: HEX.lblue }, line: { color: HEX.lblue }, objectName: oname("thay đổi") });
s.addText([{ text: "Thay đổi tương ứng:", options: { bold: true, fontSize: 14, color: HEX.blue, breakLine: true } },
  { text: "cửa sổ trượt, đối chứng độ dài, đánh giá theo cặp, cặp vá sau mốc, lọc trùng", options: { fontSize: 12 } }],
  { x: 5.25, y: 4.1, w: 4.15, h: 0.72, color: HEX.ink, valign: "middle", isTextBox: true, margin: 0 });
s.addNotes("V1, V2 từ exp1; V3, V4 từ exp3 và 5g; V5 từ 5g; V6 từ exp4 và 5d; V7 từ exp4. Mỗi vấn đề dẫn đến một quy tắc đánh giá hoặc một thay đổi thiết kế mà các thử nghiệm sau đều phải tuân theo.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vấn đề phát hiện được" });
s.addText("V3: độ dài là một lối tắt lớn", { placeholder: "title" });
stat(s, 0.5, 1.4, 4.2, "86,97%", "cặp kiểm thử PrimeVul có bản đã vá dài hơn bản lỗi", HEX.orange);
stat(s, 5.3, 1.4, 4.2, "ROC-AUC 0,8121", "của quy tắc chỉ đếm ký tự, gần bằng mô hình huấn luyện lại (0,83)", HEX.orange, 36);
s.addText("Huấn luyện lại LineVul trên PrimeVul (exp3) đạt ROC-AUC 0,83, nhưng hồi quy chỉ dùng độ dài cũng đạt 0,813. Vì vậy, mọi bảng kết quả của đồ án đều có dòng đối chứng độ dài, và chỉ số chính được tính trên cặp bản lỗi – bản đã vá.", { x: 0.5, y: 3.55, w: 9.0, h: 1.2, fontSize: 15, color: HEX.ink, isTextBox: true });
note(s, "Nguồn: exp3, 5g (e4_fulltest_trivial), 5e primevul_audit.md");
s.addNotes("Một con số ROC-AUC cao mà không kèm đối chứng độ dài thì chưa thể nói mô hình thực sự nhận ra lỗi.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vấn đề phát hiện được" });
s.addText("V5: điểm cao trên dữ liệu cũ do mô hình nhớ", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Net cao nhất của LLM mạnh", labels: ["Linux, vá trước mốc", "Linux, vá sau mốc", "Dự án khác, vá sau mốc"], values: [75.6, 20.0, 44.4] },
], { x: 0.4, y: 1.15, w: 5.6, h: 3.75, barDir: "col", barGapWidthPct: 70, chartColors: [HEX.orange, HEX.gray, HEX.gray],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 90, valAxisMajorUnit: 15,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
  showTitle: true, title: "Fable 5.2 đánh giá mù, Net theo câu trả lời có/không (%), lần chấm cao nhất", titleFontSize: 13, titleColor: "1F2937", ...chartText });
card(s, 6.3, 1.25, 3.2, 1.65, "Khoảng thực tế", "Sau mốc: +6,7…+20,0 (Linux) và +37,8…+44,4 (dự án khác) qua hai lần chấm");
card(s, 6.3, 3.1, 3.2, 1.75, "Hệ quả", "Mô hình đã tiền huấn luyện phải được đánh giá trên cặp vá sau mốc giới hạn kiến thức", { fill: HEX.lorange, tcolor: HEX.orange });
note(s, "Nguồn: thử nghiệm 5g");
s.addNotes("Cùng một LLM, cùng nguồn nhân Linux và cùng quy tắc chọn cặp: cặp vá trước mốc đạt +75,6, cặp vá sau mốc chỉ +6,7 đến +20,0. Chỉ nhóm nhân Linux có cặp vá trước mốc. Với các dự án C/C++ khác, dù chỉ đọc thân hàm, LLM vẫn đạt +37,8 đến +44,4. Lý do nhóm nhân Linux thấp hơn vẫn là giả thuyết (có thể thông tin cần thiết nằm ngoài hàm).");

// ==================================================================== Tách hai phần
pres.addSection({ title: "Tách hai bài toán" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Tách hai bài toán" });
s.addText("Vì sao tách mức dòng và mức hàm", { placeholder: "title" });
s.addTable([
  [head("Khâu"), head("Mức dòng"), head("Mức hàm")],
  [cell("Câu hỏi", { bold: true }), cell("Nên xem dòng nào trước?"), cell("Hàm có lỗ hổng không?")],
  [cell("Nhãn huấn luyện", { bold: true }), cell("Dòng bị bản vá sửa hoặc xoá"), cell("Cặp bản lỗi – bản đã vá")],
  [cell("Lối tắt cần ngăn", { bold: true }), cell("Dòng dài, dòng “trông nguy hiểm”"), cell("Độ dài hàm; việc nhớ bản vá")],
  [cell("Đối chứng", { bold: true }), cell("Chọn dòng dài nhất, chọn ngẫu nhiên (cùng NMS)"), cell("Quy tắc độ dài; cặp vá sau mốc")],
  [cell("Chỉ số", { bold: true }), cell("Hunk±2 Top-k", { color: HEX.blue, bold: true }), cell("Net trên cặp", { color: HEX.orange, bold: true })],
], { x: 0.5, y: 1.2, w: 9.0, colW: [2.0, 3.5, 3.5], rowH: 0.5, border: { type: "solid", pt: 0.75, color: "C9CED4" }, objectName: "bảng hai bài toán" });
s.addText("LineVul lấy điểm dòng từ bộ phân loại hàm, nên khi hàm dài bị cắt thì điểm dòng cũng mất. Tách riêng giúp mỗi bài toán học đúng tín hiệu, so với đúng đối chứng, và thất bại của bài toán này không kéo theo bài toán kia.",
  { x: 0.5, y: 4.3, w: 9.0, h: 0.75, fontSize: 14, color: HEX.ink, isTextBox: true, margin: 0 });
s.addNotes("Hai bài toán khác nhau ở mọi khâu: câu hỏi, nhãn, lối tắt, đối chứng và chỉ số. Nếu gộp chung như LineVul thì khó biết thất bại nằm ở đâu.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Tách hai bài toán" });
s.addText("Bằng chứng ủng hộ việc tách", { placeholder: "title" });
stat(s, 0.5, 1.3, 2.8, "47,6%", "cặp xếp đúng khi lấy điểm dòng cao nhất làm điểm hàm (50% = đoán ngẫu nhiên)", HEX.gray);
stat(s, 3.6, 1.3, 2.8, "0,00", "chênh lệch Net khi thay gợi ý ngẫu nhiên bằng gợi ý dòng thật cho LLM 9B", HEX.gray);
stat(s, 6.7, 1.3, 2.8, "56,3%", "mô hình định vị dòng nhỏ; mô hình 7B học phân loại hàm đạt 52,4%, không hơn (Hunk±2 Top-3)", HEX.blue);
s.addText("Mô hình định vị dòng chỉ ra đúng vị trí, nhưng chính điểm số đó không phân biệt được bản lỗi với bản đã vá; gợi ý dòng tốt hơn (41,0% so với 29,5% trúng dòng lỗi, chưa có khoảng tin cậy) cũng không giúp LLM phát hiện ở mức hàm. Ngược lại, học phân loại hàm không giúp định vị dòng tốt hơn.",
  { x: 0.5, y: 3.55, w: 9.0, h: 1.2, fontSize: 15, color: HEX.ink, isTextBox: true });
note(s, "Nguồn: 5a pair_protocol.json, 5b README, 5f qwen_line_occlusion.md");
s.addNotes("Ba kết quả cùng cho thấy định vị dòng và phát hiện ở mức hàm cần những tín hiệu học khác nhau. Một cách giải thích hợp lý (chưa kiểm chứng riêng): mô hình định vị dòng học được những chỗ thường có lỗi, mà những chỗ này có ở cả hai phiên bản.");

// ==================================================================== Mức dòng
pres.addSection({ title: "Mức dòng" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mức dòng" });
s.addText("Mức dòng: cách làm", { placeholder: "title" });
const flow = ["Hàm C/C++", "Cửa sổ trượt\n2048 token", "ModernBERT-base\nchấm điểm từng dòng", "Chọn vùng bằng NMS\n(bán kính 3 dòng)", "3 dòng đáng nghi nhất"];
flow.forEach((t, i) => {
  const x = 0.5 + i * 1.86;
  box(s, x, 1.35, 1.6, 1.05, t, i === 2 ? HEX.lblue : HEX.lgray, { edge: i === 2 ? HEX.blue : undefined, size: 13 });
  if (i < flow.length - 1) arrow(s, x + 1.6, 1.875, x + 1.86, 1.875);
});
card(s, 0.5, 2.8, 2.85, 2.0, "Nhãn", "Dòng của bản lỗi bị bản vá xoá hoặc sửa được gán nhãn 1 (tạo bằng difflib); bổ sung 80.000 hàm không có lỗi.");
card(s, 3.575, 2.8, 2.85, 2.0, "Huấn luyện", "Mỗi dòng một điểm (trung bình biểu diễn các token trong dòng); hàm mất mát BCE theo dòng; dữ liệu là tập huấn luyện của PrimeVul.");
card(s, 6.65, 2.8, 2.85, 2.0, "Đối chứng", "Chọn dòng dài nhất và chọn dòng ngẫu nhiên, cũng được áp dụng đúng bước NMS như mô hình.");
s.addNotes("Mô hình cuối là eval_pv1_best (thử nghiệm 5a). Cửa sổ trượt khắc phục giới hạn 512 token. NMS giúp k dòng gợi ý rơi vào k vùng khác nhau; vì bản thân NMS đã làm tăng độ bao phủ, bước này cũng phải được áp dụng cho các phương pháp đối chứng.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mức dòng" });
s.addText("Mức dòng: kết quả dương", { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "ModernBERT học nhãn theo dòng", labels: ["PrimeVul (357 hàm)", "Cặp tự thu thập (94 hàm)"], values: [56.3, 52.1] },
  { name: "Chọn dòng dài nhất", labels: ["PrimeVul (357 hàm)", "Cặp tự thu thập (94 hàm)"], values: [42.9, 36.2] },
  { name: "Chọn ngẫu nhiên", labels: ["PrimeVul (357 hàm)", "Cặp tự thu thập (94 hàm)"], values: [42.8, 39.7] },
], { x: 0.4, y: 1.15, w: 5.6, h: 3.75, barDir: "col", barGapWidthPct: 60, chartColors: [HEX.blue, HEX.gray, "C9CED4"],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 70, valAxisMajorUnit: 10,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 11, legendFontFace: "+mn-lt",
  showTitle: true, title: "Hunk±2 Top-3 (%)", titleFontSize: 13, titleColor: "1F2937", ...chartText });
card(s, 6.3, 1.15, 3.2, 1.15, "+13 điểm", "so với hai phương pháp đối chứng cùng quy trình, trên PrimeVul", { size: 13 });
card(s, 6.3, 2.45, 3.2, 1.15, "Hàm dài: 40,9%", "Exact Top-10 ở 132 hàm bị LineVul cắt mất dòng lỗi (LineVul đọc theo cửa sổ trượt: 28,8%; đối chứng: 30,3 / 22,5)", { size: 12 });
card(s, 6.3, 3.75, 3.2, 1.15, "Duy trì trên dữ liệu chưa học", "52,1% so với 36,2% và 39,7% trên 94 hàm thuộc 148 cặp tự thu thập", { size: 13 });
note(s, "Tính trên hàm có dòng bị sửa. Nguồn: 5a nms_hunk_rescore.md (.json, nhóm C), 5j d0_report.md mục 5, exp2");
s.addNotes("Mô hình nhỏ, chạy được trên máy phổ thông, không kém mô hình 7B tinh chỉnh LoRA ở mức dòng (56,3 so với 52,4, chưa có khoảng tin cậy). Lưu ý khi so sánh hàm dài: LineVul huấn luyện trên Big-Vul, còn mô hình này huấn luyện trên PrimeVul. Tính trên cả 148 cặp: 52,0 so với 37,2 / 40,8. Hạn chế: nhóm bản vá chỉ thêm dòng khó hơn (46,4%), và ở nhóm này một quy tắc không cần học đạt 47,3%.");

// ==================================================================== Mức hàm
pres.addSection({ title: "Mức hàm" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mức hàm" });
s.addText("Mức hàm: các hướng đã thử", { placeholder: "title" });
const tries = [
  ["Điểm dòng → điểm hàm (5a)", "Net +0,5"],
  ["Gợi ý dòng cho LLM 9B (5b)", "không hơn gợi ý ngẫu nhiên"],
  ["Probe, LoRA trên mô hình 7B (5e, 5f)", "Net từ +1 đến +7"],
  ["Phán đoán cục bộ quanh vị trí sửa (5k)", "không hơn TF-IDF"],
  ["Phân tích tĩnh làm bước lọc (5l)", "không hơn đặt cảnh báo ngẫu nhiên"],
  ["Mô hình mã nguồn mở 27B (5m)", "không ổn định"],
];
tries.forEach(([t, r], i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.5 + col * 4.6, y = 1.25 + row * 1.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 4.4, h: 1.0, rectRadius: 0.08, fill: { color: HEX.lgray }, line: { color: HEX.lgray }, objectName: oname(`thử ${i}`) });
  s.addShape(pres.shapes.OVAL, { x: x + 0.15, y: y + 0.3, w: 0.4, h: 0.4, fill: { color: HEX.gray }, line: { color: HEX.gray }, objectName: oname(`dấu thử ${i}`) });
  s.addText("−", { x: x + 0.15, y: y + 0.3, w: 0.4, h: 0.4, fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", isTextBox: true, margin: 0 });
  s.addText([{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: r, options: { fontSize: 13, color: "4B5563" } }],
    { x: x + 0.7, y: y + 0.08, w: 3.6, h: 0.84, color: HEX.ink, valign: "middle", isTextBox: true, margin: 0 });
});
note(s, "Ngưỡng đạt: Net ≥ +14. Từ 5e trở đi, mỗi hướng có ngưỡng đặt trước; không đạt thì dừng, không thử thêm biến thể.", 4.9);
s.addNotes("Tổng cộng hơn mười hướng tiếp cận. Từ 5e trở đi, mỗi hướng đều có ngưỡng đạt và điều kiện dừng viết trước khi chạy; không đạt thì dừng.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mức hàm" });
s.addText("Mức hàm trên 45 cặp mới (e7_post)", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{
  name: "Net@med (%)",
  labels: ["Quy tắc độ dài", "Phân tích tĩnh", "ModernBERT (5a)", "Probe 7B (5e)", "LoRA 7B (5f)", "27B hỏi trực tiếp", "27B có suy luận, lần 1", "27B có suy luận, lần 2"],
  values: [2.2, 0.0, -2.2, 6.7, 2.2, 6.7, 33.3, 15.6],
}], { x: 0.4, y: 1.1, w: 6.0, h: 3.8, barDir: "bar", barGapWidthPct: 45, chartColors: [HEX.blue], invertedColors: [HEX.blue],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.0;-0.0;0.0", valAxisMinVal: -10, valAxisMaxVal: 40, valAxisMajorUnit: 10,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false, catAxisOrientation: "maxMin",
  showTitle: true, title: "Net@med (%)", titleFontSize: 13, titleColor: "1F2937", ...chartText });
card(s, 6.7, 1.25, 2.8, 1.65, "LLM mạnh", "+37,8 … +44,4 (Net theo câu trả lời có/không) trên cùng các cặp; không chạy được trên máy 15–20 GB", { fill: HEX.lorange, tcolor: HEX.orange, size: 13 });
card(s, 6.7, 3.1, 2.8, 1.75, "Mô hình của đồ án", "từ −2,2 đến +6,7, trừ một lần chạy 27B có suy luận");
note(s, "Nguồn: 5h post148_report.md, 5l e0_report.md, 5m e1_report");
s.addNotes("Khoảng cách lớn giữa các mô hình chạy được trên máy phổ thông và LLM mạnh. Lần chạy 27B có suy luận đạt +33,3 là ngoại lệ; slide sau kiểm tra lại kết quả này.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Mức hàm" });
s.addText("Kiểm tra lại +33,3: không lặp lại được", { placeholder: "title" });
stat(s, 0.5, 1.4, 2.8, "+33,3", "lần chạy 1 trên 45 cặp; khoảng tin cậy [+20,0; +46,7]", HEX.blue);
stat(s, 3.6, 1.4, 2.8, "+15,6", "lần chạy 2, cùng 45 cặp, seed khác", HEX.gray);
stat(s, 6.7, 1.4, 2.8, "+2,1", "145 cặp mới khác; tỉ lệ xếp đúng cặp 49,3%", HEX.gray);
s.addText("Hai lần chạy chỉ xếp hai phiên bản theo cùng một thứ tự ở 28/45 cặp. Nhờ quy trình yêu cầu lặp lại và kiểm tra trên tập lớn hơn, con số +33,3 đã không bị báo cáo nhầm là đạt.", { x: 0.5, y: 3.65, w: 9.0, h: 1.0, fontSize: 15, color: HEX.ink, isTextBox: true });
note(s, "Nguồn: 5m results/e1_report");
s.addNotes("Bài học về cỡ mẫu: với 45 cặp, khoảng tin cậy rộng tới 27 điểm, và một lần lấy mẫu may mắn có thể trông như một kết quả chắc chắn.");

// ==================================================================== Điểm nghẽn
pres.addSection({ title: "Điểm nghẽn" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Điểm nghẽn" });
s.addText("Điểm nghẽn: thiếu phiên bản để so sánh", { placeholder: "title" });
stat(s, 0.5, 1.4, 2.8, "49,3%", "cặp xếp đúng khi chấm từng hàm riêng lẻ (145 cặp mới; 50% = đoán ngẫu nhiên)", HEX.gray);
stat(s, 3.6, 1.4, 2.8, "95,8%", "chỉ ra đúng bản lỗi khi xem cả hai phiên bản (190 cặp; quy tắc độ dài 87,9%)", HEX.orange);
stat(s, 6.7, 1.4, 2.8, "90,0%", "ở 20 cặp có bản đã vá ngắn hơn; quy tắc độ dài đạt 0%", HEX.orange);
s.addText("Cùng một mô hình 27B. Có hai bức tranh thì dễ tìm ra điểm khác nhau; chỉ có một bức thì khó biết nó có bị vẽ sai hay không. Nhiễu chỉ chiếm khoảng 20% phương sai, nên nguyên nhân là mô hình thiếu khả năng tự tìm ra phần còn thiếu, không phải do may rủi.", { x: 0.5, y: 3.6, w: 9.0, h: 1.2, fontSize: 15, color: HEX.ink, isTextBox: true });
note(s, "Nguồn: 5n e3_report.md, so_sanh_huong_moi/phan_tich.md");
s.addNotes("Thử nghiệm 5n. Đây chỉ là giới hạn trên, vì khi sử dụng thực tế không có bản đã vá. Kết quả này giải thích vì sao mọi cách đánh giá một hàm riêng lẻ trước đó đều thất bại. Con số 95,8% là của cách hỏi có suy luận (mỗi cặp hỏi một thứ tự, cân bằng giữa hai thứ tự); cách hỏi trực tiếp theo cả hai thứ tự đạt 92,9%, và 85,0% ở các cặp có bản đã vá ngắn hơn. Slide sau cho biết mô hình dựa vào đâu để nhận ra bản đã vá.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Điểm nghẽn" });
s.addText("Mô hình nhận ra bản đã vá nhờ đâu?", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{
  name: "Tỉ lệ chỉ ra đúng bản lỗi (%)",
  labels: ["Mã gốc", "Đổi tên do dự án đặt", "Bỏ thêm chú thích, chuỗi", "Đổi cả tên thư viện"],
  values: [92.9, 83.4, 71.1, 70.5],
}], { x: 0.4, y: 1.1, w: 5.7, h: 3.8, barDir: "col", barGapWidthPct: 55, chartColors: [HEX.blue, HEX.blue, HEX.orange, HEX.orange],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 20,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
  showTitle: true, title: "So sánh hai phiên bản sau khi đổi tên (190 cặp, hỏi trực tiếp)", titleFontSize: 13, titleColor: "1F2937", ...chartText });
card(s, 6.4, 1.2, 3.1, 1.75, "Khoảng một nửa nhờ chữ", "Bỏ tên gọi, chú thích và chuỗi: 92,9% → 71,1%; tên thư viện gần như không đóng góp", { fill: HEX.lorange, tcolor: HEX.orange, size: 13 });
card(s, 6.4, 3.1, 3.1, 1.75, "Chỉ còn cấu trúc", "Thua quy tắc độ dài (85,8%), ngang quy tắc “bản có ít phép kiểm hơn là bản lỗi” (74,2%)", { size: 13 });
note(s, "Nguồn: 5p results/e5_report/e5_report.md (một lần chạy)");
s.addNotes("Thử nghiệm 5p, thử nghiệm cuối cùng của đồ án. Tên do dự án đặt được đổi thành tên vô nghĩa, rồi bỏ chú thích và chuỗi, rồi đổi cả tên hàm thư viện; hai phiên bản của một cặp dùng chung bảng đổi tên. Ngay trên mã gốc, cách hỏi trực tiếp chưa tách được khỏi quy tắc độ dài (hiệu +5,0, khoảng tin cậy chứa 0); bằng chứng mô hình không chỉ đếm độ dài vẫn là 20 cặp có bản đã vá ngắn hơn, nơi mô hình còn 80–85% sau khi đổi tên, nhưng mẫu này quá nhỏ.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Điểm nghẽn" });
s.addText("Đổi cách hỏi: “hãy sửa lỗ hổng nếu có”", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{
  name: "Net@med (%)",
  labels: ["Quy tắc độ dài", "Hỏi trực tiếp", "Hỏi có suy luận", "Tự sửa rồi so sánh"],
  values: [2.1, 2.1, 2.1, 11.7],
}], { x: 0.4, y: 1.1, w: 5.7, h: 3.8, barDir: "bar", barGapWidthPct: 55, chartColors: [HEX.gray, HEX.blue, HEX.blue, HEX.orange],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.0;-0.0;0.0", valAxisMinVal: 0, valAxisMaxVal: 16, valAxisMajorUnit: 4,
  valGridLine: { color: HEX.grid, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false, catAxisOrientation: "maxMin",
  showTitle: true, title: "Cùng mô hình 27B, 145 cặp mới giữ riêng để kiểm tra", titleFontSize: 13, titleColor: "1F2937", ...chartText });
card(s, 6.4, 1.2, 3.1, 1.75, "+11,7 [+4,8; +18,6]", "Tín hiệu đầu tiên ở mức hàm duy trì được trên dữ liệu mới; chưa đạt ngưỡng +14", { fill: HEX.lorange, tcolor: HEX.orange, size: 13 });
card(s, 6.4, 3.1, 3.1, 1.75, "Đến từ quyết định sửa", "Bỏ bước so sánh, Net không đổi. Bỏ 65 cặp FFmpeg: +15,0 (hỏi có suy luận: +10,0).", { size: 13 });
note(s, "Nguồn: 5m e1_report/ext/report.md, 5o e4_report (e7_post_ext145.md, e4_summary.json)");
s.addNotes("Thử nghiệm 5o. Mô hình chỉ được xem một hàm và được yêu cầu viết lại với thay đổi nhỏ nhất để sửa lỗ hổng, hoặc giữ nguyên nếu không có lỗ hổng. Ban đầu, đồ án dự kiến bước so sánh hàm gốc với bản sửa sẽ tạo ra khả năng phân biệt. Tuy nhiên, kiểm tra bổ sung sau khi chạy cho thấy bộ so sánh hỏi trực tiếp gần như luôn cho rằng bản tự sửa an toàn hơn: 97,5% với bản lỗi và 97,8% với bản đã vá, dù chính bộ so sánh này đạt 92,9% khi so với bản đã vá thật. Vì vậy, toàn bộ khả năng phân biệt đến từ việc mô hình chọn sửa hay giữ nguyên.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Điểm nghẽn" });
s.addText("Hai hướng cải thiện cho vòng sau", { placeholder: "title" });
stat(s, 0.5, 1.4, 2.8, "41,6%", "bản lỗi được mô hình sửa", HEX.blue);
stat(s, 3.6, 1.4, 2.8, "24,2%", "bản đã vá vẫn bị sửa (báo nhầm)", HEX.orange);
stat(s, 6.7, 1.4, 2.8, "62,0%", "bản lỗi bị sửa có vị trí sửa gần vùng sửa thật (chưa có đối chứng)", HEX.gray);
s.addText([
  { text: "Vì điểm số thực chất là có sửa / không sửa, Net@med = 41,6 − 24,2 ≈ +17,4 trên 190 cặp.", options: { breakLine: true } },
  { text: "Nếu chỉ một tỉ lệ thay đổi (giả định): giảm sửa nhầm còn 10% → khoảng +32; tăng sửa bản lỗi lên 60% → khoảng +36.", options: {} },
], { x: 0.5, y: 3.6, w: 9.0, h: 1.2, fontSize: 15, color: HEX.ink, isTextBox: true, paraSpaceAfter: 6 });
note(s, "Nguồn: 5o README mục “Kết quả chính”");
s.addNotes("Net@med đúng bằng hiệu của hai tỉ lệ sửa (đây là đẳng thức, không phải một mô hình ước lượng từ số liệu). Hai con số +32 và +36 giả định tỉ lệ còn lại giữ nguyên, chưa được kiểm chứng. Đây là hai hướng cho vòng phát triển tiếp theo; cần thêm ngân sách và phải được duyệt trước.");

// ==================================================================== Kết quả cuối
pres.addSection({ title: "Kết quả cuối" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Kết quả cuối" });
s.addText("Kết quả cuối cùng của hai bài toán", { placeholder: "title" });
s.addTable([
  [head("Bài toán"), head("Cách làm cuối cùng"), head("Kết quả"), head("Ngưỡng đạt")],
  [cell("Mức dòng", { bold: true, color: HEX.blue }), cell("ModernBERT-base, cửa sổ trượt 2048 token, NMS"), cell("Hunk±2 Top-3 56,3% so với 42,9 / 42,8%; 52,1% so với 36,2 / 39,7% trên cặp tự thu thập"), cell("Đạt", { bold: true, color: HEX.blue })],
  [cell("Mức hàm (15–20 GB, chỉ thân hàm)", { bold: true, color: HEX.orange }), cell("Qwen3.8-27B 4-bit: tự sửa rồi so sánh (trùng với quyết định có sửa)"), cell("Net@med +11,7 [+4,8; +18,6] trên 145 cặp mới (190 cặp: +17,4)"), cell("Chưa đạt (chưa kết luận)", { bold: true, color: HEX.orange })],
  [cell("Mức hàm khi có bản đã vá", { bold: true }), cell("27B so sánh hai phiên bản"), cell("92,9–95,8% chỉ ra đúng bản lỗi (quy tắc độ dài 87,9%); một nửa nhờ chữ"), cell("Giới hạn trên")],
], { x: 0.5, y: 1.25, w: 9.0, colW: [2.1, 2.7, 2.8, 1.4], rowH: [0.45, 0.95, 0.95, 0.6], border: { type: "solid", pt: 0.75, color: "C9CED4" }, objectName: "bảng kết quả cuối" });
s.addText("Bài toán mức dòng đạt mục tiêu đề ra. Bài toán mức hàm chưa giải quyết được trong điều kiện chỉ dùng thân hàm và máy 15–20 GB, nhưng đã tìm ra cách hỏi cho tín hiệu thật trên dữ liệu mới.",
  { x: 0.5, y: 4.3, w: 9.0, h: 0.7, fontSize: 14, color: HEX.ink, isTextBox: true, margin: 0 });
s.addNotes("Nguồn: 5a, 5j, 5n, 5o. Dòng “giới hạn trên” chỉ cho biết mô hình có khả năng nhận ra bản đã vá; khi sử dụng thực tế không có bản đã vá.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Kết quả cuối" });
s.addText("Quy trình đề xuất: kết hợp hai khâu", { placeholder: "title" });
box(s, 0.5, 1.25, 1.6, 0.95, "Hàm C/C++\nchỉ mã nguồn", HEX.lgray);
box(s, 2.5, 1.25, 2.6, 0.95, "27B 4-bit: “sửa lỗ hổng nếu có,\nnếu không thì giữ nguyên”", HEX.lorange, { edge: HEX.orange, size: 12 });
box(s, 5.5, 1.25, 1.5, 0.95, "Mô hình\ncó sửa?", "FFFFFF", { edge: HEX.muted });
box(s, 7.5, 1.25, 2.0, 0.95, "Không: xếp cuối\ndanh sách kiểm tra", HEX.lgray);
arrow(s, 2.1, 1.725, 2.5, 1.725);
arrow(s, 5.1, 1.725, 5.5, 1.725);
arrow(s, 7.0, 1.725, 7.5, 1.725);
box(s, 5.5, 2.75, 1.5, 0.95, "Có: hàm\nđáng nghi", HEX.lorange);
arrow(s, 6.25, 2.2, 6.25, 2.75);
box(s, 2.5, 2.75, 2.6, 0.95, "ModernBERT chỉ ra\n3 dòng đáng nghi nhất", HEX.lblue, { edge: HEX.blue });
arrow(s, 5.5, 3.225, 5.1, 3.225);
box(s, 0.5, 2.75, 1.6, 0.95, "Người kiểm tra\nxem 3 vùng này", HEX.lgray);
arrow(s, 2.5, 3.225, 2.1, 3.225);
s.addText([
  { text: "Khâu mức hàm: +11,7 trên 145 cặp mới (chưa kết luận).", options: { color: HEX.orange, breakLine: true } },
  { text: "Khâu định vị dòng: 56,3% (PrimeVul), 52,1% (cặp tự thu thập).", options: { color: HEX.blue } },
], { x: 0.5, y: 3.95, w: 6.0, h: 0.8, fontSize: 14, isTextBox: true, margin: 0, paraSpaceAfter: 4 });
note(s, "Hai khâu được đánh giá riêng; toàn bộ chuỗi kết hợp chưa được đánh giá.", 4.85);
s.addNotes("Đây là cách sử dụng đề xuất cho hai kết quả; việc dùng trực tiếp quyết định sửa mới là đề xuất, chưa được thử riêng. Bản sửa của mô hình 27B có thể đóng vai trò gợi ý vị trí (62,0% số bản lỗi bị sửa có vị trí sửa gần vùng sửa thật), nhưng chưa có đối chứng với cách sửa ngẫu nhiên. Vì toàn bộ chuỗi chưa được đánh giá nên không nêu con số chung.");

// ==================================================================== Kết luận
pres.addSection({ title: "Kết luận" });
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Kết luận" });
s.addText("Kết luận", { placeholder: "title" });
s.addText([
  { text: "Từ LineVul, đồ án phát hiện bảy vấn đề và điều chỉnh cách học, cách đánh giá tương ứng.", options: { bullet: true, breakLine: true } },
  { text: "Tách hai bài toán. Mức dòng: đạt, hơn đối chứng 13 điểm, duy trì trên dữ liệu chưa học.", options: { bullet: true, breakLine: true } },
  { text: "Mức hàm: chưa đạt ngưỡng. Mô hình nhận ra bản đã vá khi so sánh, nhưng không tự tìm ra lỗi.", options: { bullet: true, breakLine: true } },
  { text: "Yêu cầu “sửa lỗ hổng nếu có”: +11,7 trên cặp mới, tín hiệu thật đầu tiên.", options: { bullet: true, breakLine: true } },
  { text: "Tiếp theo: dùng trực tiếp quyết định sửa, giảm sửa nhầm, thu thập thêm cặp mới.", options: { bullet: true } },
], { placeholder: "body", fontSize: 16, paraSpaceAfter: 6 });
s.addNotes("Phương pháp đánh giá là đóng góp xuyên suốt: đối chứng độ dài, cặp vá sau mốc giới hạn kiến thức, ngưỡng đặt trước. Thử nghiệm cuối cùng (5p) cho thấy khoảng một nửa khả năng nhận ra bản đã vá dựa vào tên gọi và chú thích. Ngày 12/12/2026 đã chốt kết luận cho hướng dùng mô hình 27B: mức hàm chưa giải quyết được trong điều kiện của đồ án. Các hướng tiếp theo là đề xuất nếu đề tài được tiếp tục.");

pres.addSection({ title: "Phụ lục" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Phụ lục" });
s.addText("Phụ lục: thuật ngữ chính", { placeholder: "title" });
const term = (t) => cell(t, { bold: true, fontSize: 12 });
const mean = (t) => cell(t, { fontSize: 12 });
s.addTable([
  [head("Thuật ngữ"), head("Giải thích"), head("Thuật ngữ"), head("Giải thích")],
  [term("Net"), mean("% cặp đúng ở cả hai phiên bản − % cặp sai ngược; 0 = tung đồng xu"), term("Cặp mới"), mean("cặp vá sau mốc giới hạn kiến thức, nên mô hình chưa thấy bản vá")],
  [term("Net@med"), mean("Net với ngưỡng trung vị (buộc báo lỗi 50%)"), term("e7_post, ext"), mean("dự án ngoài nhân Linux, vá sau mốc; 145 cặp bổ sung")],
  [term("Hunk±2 Top-3"), mean("trong 3 dòng gợi ý có ít nhất một dòng cách dòng bị sửa ≤ 2 dòng"), term("Ngưỡng đạt, điều kiện dừng"), mean("ấn định trước khi chạy: đạt thì tiếp tục, rơi vào điều kiện dừng thì dừng")],
  [term("NMS"), mean("chọn một dòng thì bỏ qua các dòng lân cận, để gợi ý trải ra nhiều vùng"), term("Chưa kết luận"), mean("kết quả nằm giữa ngưỡng đạt và điều kiện dừng")],
  [term("Lối tắt độ dài"), mean("đoán đúng nhờ bản đã vá thường dài hơn"), term("So sánh hai phiên bản"), mean("xem cả hai phiên bản; chỉ là giới hạn trên")],
  [term("Đối chứng"), mean("cách làm đơn giản, xử lý như mô hình để so sánh"), term("Tự sửa rồi so sánh"), mean("mô hình tự sửa một hàm rồi so sánh với hàm gốc")],
], { x: 0.5, y: 1.2, w: 9.0, colW: [1.45, 3.05, 1.45, 3.05], rowH: 0.5, border: { type: "solid", pt: 0.75, color: "C9CED4" }, objectName: "bảng thuật ngữ" });
note(s, "Bảng đầy đủ (từ viết tắt và thuật ngữ) nằm ở phần đầu báo cáo Word và trong docs/BO_DO.md.", 4.9);
s.addNotes("Dùng slide này khi trả lời câu hỏi về chỉ số. Net là chỉ số chính ở mức hàm; Hunk±2 Top-3 là chỉ số chính ở mức dòng.");

s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Phụ lục" });
s.addText("Phụ lục: mã nguồn và cách chạy lại", { placeholder: "title" });
s.addTable([
  [head("Khâu"), head("Script (experiments/exp5_line_labels/)"), head("Nơi chạy")],
  [cell("Tạo nhãn theo dòng"), cell("prepare_primevul_lines.py (preset prep_pv_b80k)"), cell("Colab")],
  [cell("Huấn luyện mô hình định vị dòng"), cell("train_lines.py (preset pv1)"), cell("Colab GPU")],
  [cell("Đánh giá mô hình định vị dòng"), cell("eval_ckpt.py, score_extra_pairs_lines.py, audit_d0_local.py"), cell("Colab GPU, máy cá nhân")],
  [cell("Mức hàm: tự sửa rồi so sánh"), cell("build_e4_inputs.py → run_e4_repair.py → score_e4.py"), cell("Colab L4")],
  [cell("Chấm điểm trên cặp mới"), cell("score_post148.py"), cell("Máy cá nhân")],
], { x: 0.5, y: 1.2, w: 9.0, colW: [2.4, 4.6, 2.0], rowH: 0.5, border: { type: "solid", pt: 0.75, color: "C9CED4" }, objectName: "bảng mã" });
note(s, "Hướng dẫn: docs/TRIEN_KHAI.md. Checkpoint và bộ cặp tự thu thập: GitHub Release v1.0-nop-bai, tải bằng tai_tai_nguyen.py.", 4.5);
s.addNotes("Mô hình định vị dòng: checkpoint phát hành tại https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai, tải về data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt bằng python experiments/exp5_line_labels/tai_tai_nguyen.py. Mức hàm không có trọng số riêng, dùng nguyên Qwen3.8-27B 4-bit. Dữ liệu gốc (PrimeVul) được vm.py tự tải; bộ cặp mới nằm trong gói dữ liệu nộp kèm.");

(async () => {
  const out = path.join(__dirname, "IE105_trinh_bay.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
