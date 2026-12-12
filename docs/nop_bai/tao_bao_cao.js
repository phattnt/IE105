// Báo cáo đồ án IE105 (Word), trình bày theo mẫu báo cáo đồ án môn học của UIT và quy chuẩn trình bày văn bản
// tiếng Việt: A4; Times New Roman 13; giãn dòng 1,5; cách đoạn 6 pt; lề trên 2 cm, dưới 2 cm, trái 3 cm, phải 2 cm
// (trong khoảng của Nghị định 30/2020/NĐ-CP: trên/dưới 20–25 mm, trái 30–35 mm, phải 15–20 mm).
// Mọi số chép từ file kết quả trong repo; nguồn ghi dưới bảng/hình và trong docs/DINH_HUONG.md.
// Không sửa tay file .docx: sửa script này rồi chạy lại.
//   node docs/nop_bai/tao_bao_cao.js   (NODE_PATH trỏ tới thư mục node_modules có package `docx` 9.x)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType, HeadingLevel,
  WidthType, ShadingType, BorderStyle, LevelFormat, PageNumber, Footer, TableOfContents, StyleLevel, SectionType,
  NumberFormat, TabStopType, LeaderType, PageBorderDisplay, PageBorderOffsetFrom, PageBorderZOrder, VerticalAlign,
} = require("docx");

// ------------------------------------------------------------------ thông tin bìa (điền vào chỗ «…»; chỗ «…» được tô vàng)
const INFO = {
  dhqg: "ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH",
  truong: "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN",
  khoa: "KHOA KHOA HỌC VÀ KỸ THUẬT THÔNG TIN",
  loai: "BÁO CÁO ĐỒ ÁN MÔN HỌC",
  mon: "Nhập môn bảo đảm và an ninh thông tin – IE105.R12",
  lop: "IE105.R12",
  gvhd: "Nguyễn Tấn Cầm",
  xungHo: "thầy",   // cách gọi giảng viên trong lời cảm ơn
  sinhVien: [
    ["Trần Nguyễn Thuận Phát", "24521309"],
    ["Nguyễn Nhân Tiến Phát", "24521304"],
    ["Trịnh Tấn Phát", "24521321"],
    ["Lê Trọng Phát", "24521301"],
  ],
  noiThang: "TP. Hồ Chí Minh, tháng 12 năm 2026",
  tenDeTai: "PHÁT HIỆN VÀ ĐỊNH VỊ LỖ HỔNG TRONG HÀM C/C++ CHỈ TỪ MÃ NGUỒN",
  phuDe: "Từ LineVul đến hai bài toán tách biệt: định vị dòng lỗi và phát hiện hàm có lỗ hổng",
};
const NHOM = INFO.sinhVien.length > 1 ? "Nhóm em" : "Em";

// ------------------------------------------------------------------ định dạng
const HERE = __dirname;
const img = (f) => fs.readFileSync(path.join(HERE, "hinh", f));
const FONT = "Times New Roman";
const SZ = 26;        // 13 pt cho nội dung
const SZ_TBL = 24;    // 12 pt trong bảng, chú thích
const LINE = 360;     // giãn dòng 1,5
const CM = 567;       // 1 cm = 567 DXA
const PAGE = { width: 11906, height: 16838 };
const MARGIN = { top: 2 * CM, bottom: 2 * CM, left: 3 * CM, right: 2 * CM };
const W = PAGE.width - MARGIN.left - MARGIN.right; // 9072 DXA, khoảng 6,3 inch

// **đậm** trong chuỗi; «…» được tô vàng (chỗ cần điền)
function runs(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*|«[^»]*»)/).filter(Boolean).map((t) => {
    if (t.startsWith("**")) return new TextRun({ text: t.slice(2, -2), bold: true, ...o });
    if (t.startsWith("«")) return new TextRun({ text: t, highlight: "yellow", ...o });
    return new TextRun({ text: t, ...o });
  });
}
const p = (text, o = {}) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { firstLine: CM },
  spacing: { line: LINE, after: 120 }, ...o, children: runs(text) });
const pc = (text, o = {}, r = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: LINE, after: 0 }, ...o, children: runs(text, r) });
const h1 = (t, { first = false } = {}) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: !first, children: [new TextRun(t)] });
const h2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const h3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const front = (t, { first = false } = {}) => new Paragraph({ style: "TieuDeDau", pageBreakBefore: !first, children: [new TextRun(t)] });
const bullet = (t) => new Paragraph({ numbering: { reference: "dau", level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { line: LINE, after: 60 }, children: runs(t) });
const num = (t, inst) => new Paragraph({ numbering: { reference: "so", level: 0, instance: inst }, alignment: AlignmentType.JUSTIFIED,
  spacing: { line: LINE, after: 60 }, children: runs(t) });
// Chú thích: bảng ghi ở trên, hình ghi ở dưới; danh mục hình/bảng lấy từ hai kiểu này.
const capBang = (so, t) => new Paragraph({ style: "BangCaption", keepNext: true, children: [new TextRun({ text: `Bảng ${so}. `, bold: true }), new TextRun(t)] });
const capHinh = (so, t) => new Paragraph({ style: "HinhCaption", children: [new TextRun({ text: `Hình ${so}. `, bold: true }), new TextRun(t)] });
const nguon = (t) => new Paragraph({ style: "GhiChu", children: runs(t) });
const figure = (f, w, h) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
  children: [new ImageRun({ type: "png", data: img(f), transformation: { width: w, height: h }, altText: { title: f, description: f, name: f } })] });

const line = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const borders = { top: line, bottom: line, left: line, right: line };
function tbl(widths, rows, { firstColBold = false, align = [] } = {}) {
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths,
    alignment: AlignmentType.CENTER,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      cantSplit: true,
      children: r.map((c, j) => new TableCell({
        borders, width: { size: widths[j], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
        shading: i === 0 ? { fill: "E7E6E6", type: ShadingType.CLEAR, color: "auto" } : undefined,
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        children: [new Paragraph({ alignment: i === 0 ? AlignmentType.CENTER : (align[j] || AlignmentType.LEFT), spacing: { line: 264, after: 0 },
          children: i === 0 || (firstColBold && j === 0)
            ? [new TextRun({ text: String(c).replace(/\*\*/g, ""), bold: true, size: SZ_TBL })]
            : runs(c, { size: SZ_TBL }) })],
      })),
    })),
  });
}
const R = AlignmentType.RIGHT, Cn = AlignmentType.CENTER;

// ================================================================== BÌA
const cover = [];
cover.push(pc(INFO.dhqg, { spacing: { before: 240, after: 0 } }, { size: 26 }));
cover.push(pc(INFO.truong, {}, { size: 26, bold: true }));
cover.push(pc(INFO.khoa, {}, { size: 26, bold: true }));
cover.push(pc("———————————", { spacing: { after: 1400 } }, { size: 26 }));
cover.push(pc(INFO.loai, { spacing: { after: 120 } }, { size: 32, bold: true }));
cover.push(pc(INFO.mon, { spacing: { after: 900 } }, { size: 28 }));
cover.push(pc("ĐỀ TÀI", { spacing: { after: 120 } }, { size: 28, bold: true }));
cover.push(pc(INFO.tenDeTai, { spacing: { line: 360, after: 160 } }, { size: 36, bold: true }));
cover.push(pc(INFO.phuDe, { spacing: { after: 1300 } }, { size: 26, italics: true }));
const kv = (k, v) => new TableRow({ children: [
  new TableCell({ width: { size: 3400, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
    children: [new Paragraph({ spacing: { line: LINE, after: 0 }, children: runs(k, { size: SZ, bold: true }) })] }),
  new TableCell({ width: { size: 4600, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
    children: [new Paragraph({ spacing: { line: LINE, after: 0 }, children: runs(v, { size: SZ }) })] }),
] });
cover.push(new Table({ width: { size: 8000, type: WidthType.DXA }, columnWidths: [3400, 4600], alignment: AlignmentType.CENTER, rows: [
  kv("Giảng viên hướng dẫn:", INFO.gvhd),
  ...INFO.sinhVien.map(([ten, mssv], i) => kv(i === 0 ? "Sinh viên thực hiện:" : "", `${ten} – ${mssv}`)),
  kv("Lớp:", INFO.lop),
] }));
cover.push(pc(INFO.noiThang, { spacing: { before: 1500, after: 0 } }, { size: SZ, bold: true }));

// ================================================================== PHẦN ĐẦU (đánh số i, ii, …)
const fm = [];
fm.push(front("LỜI CẢM ƠN", { first: true }));
fm.push(p(`${NHOM} xin chân thành cảm ơn ${INFO.xungHo} ${INFO.gvhd} đã giao đề tài về LineVul và tận tình định hướng trong suốt quá trình thực hiện đồ án. Thông qua đề tài này, ${NHOM.toLowerCase()} có dịp tìm hiểu sâu một bài toán thực tế của an toàn phần mềm, đó là phát hiện lỗ hổng trong mã C/C++ chỉ dựa vào mã nguồn, đồng thời học được cách đánh giá một kết quả sao cho đáng tin cậy.`));
fm.push(p(`Do thời gian và tài nguyên tính toán còn hạn chế, báo cáo khó tránh khỏi thiếu sót. ${NHOM} rất mong nhận được những góp ý của ${INFO.xungHo} để báo cáo được hoàn thiện hơn.`));
fm.push(new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { before: 480, line: LINE }, children: runs(INFO.noiThang, { italics: true }) }));
INFO.sinhVien.forEach(([ten]) => fm.push(new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { line: LINE }, children: runs(ten, { bold: true }) })));

fm.push(front("NHẬN XÉT CỦA GIẢNG VIÊN"));
for (let i = 0; i < 22; i++) fm.push(new Paragraph({ spacing: { line: LINE, after: 0 }, tabStops: [{ type: TabStopType.RIGHT, position: W, leader: LeaderType.DOT }], children: [new TextRun("\t")] }));
fm.push(new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { before: 240, line: LINE }, children: runs("TP. Hồ Chí Minh, ngày …… tháng …… năm 2026", { italics: true }) }));
fm.push(new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { line: LINE }, children: runs("Giảng viên (ký và ghi rõ họ tên)", { bold: true }) }));

fm.push(front("MỤC LỤC"));
fm.push(new TableOfContents("Mục lục", { hyperlink: true, headingStyleRange: "1-3" }));
fm.push(front("DANH MỤC HÌNH"));
fm.push(new TableOfContents("Danh mục hình", { hyperlink: true, stylesWithLevels: [new StyleLevel("HinhCaption", 1)] }));
fm.push(front("DANH MỤC BẢNG"));
fm.push(new TableOfContents("Danh mục bảng", { hyperlink: true, stylesWithLevels: [new StyleLevel("BangCaption", 1)] }));

fm.push(front("DANH MỤC TỪ VIẾT TẮT"));
fm.push(tbl([1700, 3500, 3872], [
  ["Viết tắt", "Tiếng Anh", "Giải thích"],
  ["ASan", "AddressSanitizer", "Công cụ phát hiện lỗi bộ nhớ khi chạy chương trình (phân tích động)"],
  ["BCE", "Binary Cross-Entropy", "Hàm mất mát cho phân loại nhị phân, dùng để học nhãn theo dòng"],
  ["CI", "Confidence Interval", "Khoảng tin cậy 95%, ghi trong ngoặc vuông [cận dưới; cận trên]"],
  ["CU", "Compute Unit", "Đơn vị tính phí tài nguyên của Google Colab"],
  ["CVE", "Common Vulnerabilities and Exposures", "Mã định danh của một lỗ hổng đã được công bố"],
  ["CWE", "Common Weakness Enumeration", "Danh mục phân loại điểm yếu phần mềm"],
  ["F1", "F1 score", "Trung bình điều hoà của precision và recall"],
  ["GPU, VRAM", "Graphics Processing Unit, Video RAM", "Bộ xử lý đồ hoạ và bộ nhớ của GPU; đồ án hướng tới máy có 15–20 GB VRAM"],
  ["GRPO", "Group Relative Policy Optimization", "Một phương pháp học tăng cường; xuất hiện trong tên mô hình OpenVul-GRPO"],
  ["IFA", "Initial False Alarm", "Số dòng gợi ý sai phải đọc trước khi gặp dòng gợi ý đúng đầu tiên"],
  ["INT4", "4-bit integer", "Lượng tử hoá trọng số xuống 4 bit để mô hình lớn vừa với bộ nhớ GPU"],
  ["LLM", "Large Language Model", "Mô hình ngôn ngữ lớn"],
  ["MLP", "Multilayer Perceptron", "Mạng nơ-ron truyền thẳng nhiều lớp"],
  ["LoRA", "Low-Rank Adaptation", "Tinh chỉnh một phần nhỏ tham số dưới dạng ma trận hạng thấp"],
  ["NMS", "Non-Maximum Suppression", "Bước chọn vùng: sau khi chọn một dòng thì bỏ qua các dòng lân cận"],
  ["ROC-AUC", "Area Under the ROC Curve", "Diện tích dưới đường ROC; giá trị 0,5 tương ứng đoán ngẫu nhiên"],
  ["TF-IDF", "Term Frequency–Inverse Document Frequency", "Đặc trưng tần suất từ có trọng số; dùng làm phương pháp đối chứng ở 5k"],
  ["VD-S", "Vulnerability Detection Score", "Tỉ lệ bỏ sót lỗi khi chỉ cho phép báo nhầm 0,5% số hàm không có lỗi (chỉ số của PrimeVul)"],
]));

fm.push(front("BẢNG THUẬT NGỮ"));
fm.push(p("Bảng dưới đây giải thích các thuật ngữ dùng trong báo cáo, thống nhất với định nghĩa trong tệp docs/BO_DO.md của kho mã. Một số thuật ngữ có tên gọi ngắn khác trong tài liệu nội bộ của dự án; tên đó được ghi kèm trong phần giải thích. Các mã thử nghiệm như exp1, 5a, 5o là tên thư mục trong kho mã, danh sách đầy đủ ở Bảng 3.3."));
fm.push(tbl([2300, 2100, 4672], [
  ["Thuật ngữ", "Tiếng Anh", "Giải thích"],
  ["Bản lỗi, bản đã vá", "vulnerable / patched version", "Hai phiên bản của cùng một hàm, trước và sau commit vá lỗ hổng"],
  ["Bản vá", "patch", "Phần thay đổi (diff) của commit vá; chỉ dùng để tạo nhãn và chấm điểm"],
  ["Cặp bản lỗi – bản đã vá", "vulnerable–patched pair", "Bộ đôi (bản lỗi, bản đã vá); là đơn vị đánh giá chính ở mức hàm"],
  ["Mức hàm (phát hiện mức hàm)", "function-level detection", "Xác định một hàm có lỗ hổng hay không"],
  ["Mức dòng, định vị dòng lỗi", "line-level localization", "Xếp hạng các dòng của hàm lỗi theo mức độ đáng nghi để người kiểm tra biết nên xem dòng nào trước"],
  ["Chỉ dùng mã nguồn", "source-only", "Khi suy luận, mô hình chỉ thấy thân hàm; không dùng commit, CVE, CWE hay bản vá"],
  ["Mốc giới hạn kiến thức", "knowledge cutoff", "Thời điểm muộn nhất của dữ liệu dùng để tiền huấn luyện mô hình"],
  ["Cặp mới (cặp vá sau mốc)", "post-cutoff pairs", "Cặp có commit vá sau mốc giới hạn kiến thức, nên mô hình chưa thể thấy bản vá khi tiền huấn luyện"],
  ["148 cặp tự thu thập", "–", "Bộ cặp do đồ án tự thu thập: 90 cặp mới (vá sau mốc) và 58 cặp vá trước mốc làm đối chứng"],
  ["e5, e7; pre, post", "–", "e5: nhân Linux; e7: các dự án C/C++ khác; pre/post: vá trước/sau mốc 06/2026"],
  ["ext", "–", "145 cặp e7_post thu thập bổ sung, dùng làm phép kiểm tra độc lập ở bước cuối"],
  ["Lối tắt độ dài", "length shortcut", "Mô hình đoán đúng nhờ độ dài (bản đã vá thường dài hơn) thay vì nhờ nhận ra lỗi"],
  ["Phương pháp đối chứng", "baseline", "Cách làm đơn giản, được xử lý theo cùng quy trình với mô hình để so sánh: quy tắc độ dài, chọn dòng dài nhất, chọn dòng ngẫu nhiên"],
  ["Ngưỡng đạt, điều kiện dừng", "gate, stopping rule", "Các ngưỡng được ấn định trước khi chạy: đạt ngưỡng thì tiếp tục, rơi vào điều kiện dừng thì dừng hướng đó (tài liệu nội bộ gọi là “cổng” và “luật dừng”)"],
  ["Vùng chưa kết luận", "–", "Kết quả nằm giữa ngưỡng đạt và điều kiện dừng; người thực hiện quyết định bước tiếp theo (tài liệu nội bộ gọi là “vùng giữa”)"],
  ["Seed", "random seed", "Giá trị khởi tạo cho bộ sinh số ngẫu nhiên; chạy lại với seed khác để kiểm tra kết quả có lặp lại không"],
  ["Bootstrap", "bootstrap", "Lấy mẫu lại có hoàn lại nhiều lần để ước lượng khoảng tin cậy"],
  ["P-C, P-V, P-B, P-R", "pair outcomes", "Đúng ở cả hai phiên bản / báo cả hai có lỗi / báo cả hai không có lỗi / sai ngược ở cả hai"],
  ["Net", "–", "P-C − P-R, tính theo điểm phần trăm; Net bằng 0 tương đương tung đồng xu"],
  ["Net@med, Net@t0", "–", "Net với ngưỡng là trung vị điểm số (buộc tỉ lệ báo lỗi bằng 50%) / với ngưỡng của chính mô hình"],
  ["Tỉ lệ xếp đúng cặp", "pair ranking accuracy", "Tỉ lệ cặp mà bản lỗi có điểm cao hơn bản đã vá (hoà tính một nửa)"],
  ["Khử ảnh hưởng độ dài", "length-debiased", "Trừ đi phần điểm số có thể giải thích bằng độ dài trước khi tính"],
  ["PatchRemoves", "–", "Nhóm cặp mà bản lỗi dài hơn bản đã vá; quy tắc độ dài chỉ đúng 20% ở nhóm này"],
  ["Exact Top-k", "–", "Trong k dòng đáng nghi nhất có ít nhất một dòng lỗi thật (dòng bị bản vá sửa hoặc xoá)"],
  ["Hunk±2 Top-k", "–", "Trong k dòng đáng nghi nhất có dòng cách dòng lỗi thật không quá 2 dòng"],
  ["Nhóm A, B, C", "–", "Phân theo việc cắt ở 512 token: A – hàm nằm gọn trong 512 token; B – bị cắt nhưng vẫn thấy dòng lỗi; C – bị cắt mất toàn bộ dòng lỗi"],
  ["Bản vá chỉ thêm dòng", "add-only patch", "Bản vá không sửa, không xoá dòng nào, vì vậy bản lỗi không có nhãn theo dòng"],
  ["Cửa sổ trượt", "sliding window", "Chia hàm dài thành các đoạn chồng lên nhau để mô hình đọc được toàn bộ"],
  ["Trọng số chú ý", "attention weights", "Cơ sở để LineVul tính điểm cho từng dòng từ bộ phân loại hàm"],
  ["Probe", "probe", "Bộ phân loại nhỏ được huấn luyện trên biểu diễn của một mô hình giữ nguyên trọng số (tài liệu nội bộ gọi là “đầu dò”)"],
  ["Hỏi trực tiếp, có suy luận", "direct, reasoning", "Mô hình trả lời ngay / suy luận từng bước rồi mới trả lời"],
  ["Phán đoán cục bộ", "local verdict", "Chỉ xem một cửa sổ nhỏ quanh một vị trí để kết luận (5j, 5k; tài liệu nội bộ gọi là “phán tại chỗ”)"],
  ["So sánh hai phiên bản", "pairwise comparison", "Đưa cả hai phiên bản và hỏi phiên bản nào có lỗi; chỉ là giới hạn trên vì khi dùng thực tế không có bản đã vá"],
  ["Tự sửa rồi so sánh", "repair-then-compare", "Mô hình tự sửa một hàm, sau đó so sánh hàm gốc với bản sửa (5o)"],
  ["Chạy thử", "pilot", "Lượt chạy nhỏ để kiểm tra kỹ thuật trước lượt chạy đầy đủ"],
  ["Rò rỉ dữ liệu", "data leakage", "Dữ liệu dùng để đánh giá đã lẫn vào dữ liệu huấn luyện của mô hình"],
], { firstColBold: true }));

fm.push(front("TÓM TẮT"));
fm.push(p("**Đề tài.** Đồ án xuất phát từ LineVul, mô hình được giảng viên giao làm đề tài. LineVul dùng CodeBERT đọc 512 token đầu của một hàm C/C++ để phân loại hàm có lỗ hổng hay không, sau đó dựa vào trọng số chú ý (attention) để xếp hạng các dòng đáng nghi. Đồ án kế thừa hai câu hỏi của LineVul: **hàm này có lỗ hổng hay không** (mức hàm) và **nếu có thì lỗi nằm ở dòng nào** (mức dòng). Xuyên suốt đồ án, mô hình chỉ được nhìn mã nguồn khi suy luận."));
fm.push(p("**Các vấn đề phát hiện được.** Khi tái hiện LineVul trên bộ dữ liệu PrimeVul, đồ án nhận thấy chỉ 43,4% dòng lỗi nằm trong 512 token đầu. Ở mức hàm, kết quả gần như ngẫu nhiên khi đánh giá trên các cặp bản lỗi – bản đã vá. Ngoài ra, các chỉ số trên toàn tập kiểm thử bị độ dài hàm chi phối, đến mức một quy tắc chỉ đếm số ký tự cũng đạt ROC-AUC 0,8121. Ở các bước sau, đồ án còn phát hiện rằng điểm số cao của mô hình ngôn ngữ lớn (LLM) trên dữ liệu cũ phần lớn là do mô hình đã nhớ bản vá; bên cạnh đó là hiện tượng rò rỉ dữ liệu giữa các bộ dữ liệu."));
fm.push(p("**Tách thành hai bài toán.** Trong LineVul, điểm của từng dòng chỉ là sản phẩm phụ của bộ phân loại hàm. Vì vậy, đồ án tách thành hai bài toán riêng, mỗi bài có mô hình, nhãn huấn luyện, phương pháp đối chứng và chỉ số đánh giá riêng. Kết quả thực nghiệm ủng hộ cách tách này: khi học trực tiếp nhãn theo dòng, mô hình định vị dòng lỗi tốt, nhưng chính điểm theo dòng đó lại không dùng được để xác định hàm có lỗi (chỉ xếp đúng 47,6% số cặp)."));
fm.push(p("**Mức dòng: đạt mục tiêu.** Mô hình ModernBERT-base học nhãn theo từng dòng cho kết quả như sau: trong 3 dòng được gợi ý, có ít nhất một dòng cách dòng bị sửa không quá 2 dòng ở 56,3% số hàm, so với 42,9% của cách chọn dòng dài nhất và 42,8% của cách chọn ngẫu nhiên (cùng một bước hậu xử lý). Trên 94 hàm có dòng bị sửa thuộc 148 cặp tự thu thập chưa dùng để huấn luyện, kết quả là 52,1% so với 36,2% và 39,7%. Với 132 hàm dài bị LineVul cắt mất toàn bộ dòng lỗi (Exact Top-10 bằng 0,0%, và 28,8% khi cho LineVul đọc theo cửa sổ trượt), mô hình đạt 40,9%, so với 30,3% và 22,5% của hai phương pháp đối chứng."));
fm.push(p("**Mức hàm: chưa đạt ngưỡng, nhưng đã có tín hiệu đầu tiên trên dữ liệu mới.** Hơn mười hướng tiếp cận (huấn luyện lại, gợi ý dòng, probe, LoRA, phán đoán cục bộ, công cụ phân tích tĩnh, mô hình mã nguồn mở 27B) đều không vượt được ngưỡng Net ≥ +14 một cách ổn định. Phân tích sâu hơn cho thấy điểm nghẽn như sau: khi được xem cả hai phiên bản, mô hình 27B chỉ ra đúng bản lỗi ở 92,9–95,8% số cặp mới (quy tắc độ dài đạt 87,9%; riêng các cặp có bản đã vá ngắn hơn, mô hình đạt 85,0–90,0% trong khi quy tắc độ dài đạt 0%), nhưng khi chỉ xem từng hàm riêng lẻ thì kết quả gần như ngẫu nhiên. Thử nghiệm đổi tên định danh cho thấy khoảng một nửa khả năng nhận ra bản đã vá này dựa vào tên gọi, chú thích và chuỗi ký tự. Khi đổi câu hỏi thành “hãy sửa lỗ hổng nếu có” rồi so sánh hàm gốc với bản sửa, Net@med đạt **+11,7** [+4,8; +18,6] trên 145 cặp mới giữ riêng để kiểm tra, trong khi cả hai cách hỏi “hàm có lỗ hổng không” (trực tiếp và có suy luận) chỉ đạt +2,1. Kiểm tra bổ sung cho thấy toàn bộ khả năng phân biệt này đến từ việc mô hình có sửa hàm hay không. Đây là tín hiệu đầu tiên ở mức hàm của đồ án duy trì được trên dữ liệu mới, tuy vẫn chưa đạt ngưỡng +14. Kết luận cho hướng dùng mô hình 27B được chốt ngày 12/12/2026: trong điều kiện chỉ dùng thân hàm và máy 15–20 GB, bài toán mức hàm chưa giải quyết được."));
fm.push(p("**Đóng góp về phương pháp đánh giá.** (1) Bắt buộc có đối chứng độ dài trong mọi bảng kết quả. (2) Xây dựng bộ cặp vá sau mốc giới hạn kiến thức để phân biệt trường hợp mô hình tự phát hiện lỗi với trường hợp mô hình nhớ lại bản vá. (3) Đặt ngưỡng đạt và điều kiện dừng trước khi chạy; nhờ đó, kết quả +33,3 không lặp lại được đã không bị báo cáo nhầm là đạt."));

// ================================================================== NỘI DUNG (đánh số 1, 2, …)
const body = [];
// ------------------------------------------------------------------ Chương 1
body.push(h1("CHƯƠNG 1. TỔNG QUAN", { first: true }));
body.push(h2("1.1. Đặt vấn đề"));
body.push(p("Ngôn ngữ C/C++ cho phép lập trình viên tự quản lý bộ nhớ, vì vậy mã nguồn dễ phát sinh các lỗ hổng như tràn bộ đệm, đọc ngoài vùng nhớ hay sử dụng con trỏ sau khi đã giải phóng. Việc kiểm tra thủ công từng hàm tốn nhiều công sức, do đó cần có công cụ chỉ ra hàm nào đáng nghi và trong hàm đó nên xem dòng nào trước."));
body.push(p("Đề tài được giảng viên giao là LineVul [1], một mô hình học sâu dựa trên CodeBERT thực hiện cả hai nhiệm vụ trên. Đồ án bắt đầu bằng việc tái hiện LineVul trên PrimeVul [2], bộ dữ liệu mới và được làm sạch kỹ hơn so với Big-Vul [3] mà LineVul dùng để huấn luyện. Kết quả tái hiện bộc lộ nhiều vấn đề, cả về mô hình lẫn về cách đánh giá (Chương 3). Từ đó, đồ án tách bài toán thành hai phần và thử nghiệm nhiều hướng tiếp cận cho từng phần."));
body.push(h2("1.2. Mục tiêu"));
body.push(bullet("**Mức dòng:** định vị dòng lỗi tốt hơn cả hai phương pháp đối chứng là chọn dòng dài nhất và chọn dòng ngẫu nhiên, khi cùng áp dụng một bước chọn vùng."));
body.push(bullet("**Mức hàm:** phân biệt được bản lỗi với bản đã vá của cùng một hàm mà không dựa vào độ dài và không dựa vào việc nhớ bản vá."));
body.push(bullet("**Điều kiện sử dụng thực tế:** chỉ dùng mã nguồn; chạy được trên máy phổ thông có 15–20 GB VRAM (yêu cầu bổ sung từ ngày 25/11/2026)."));
body.push(bullet("**Đánh giá đáng tin cậy:** mọi kết quả đều có đối chứng được xử lý theo cùng quy trình với mô hình, có khoảng tin cậy và được kiểm chứng trên các cặp vá sau mốc giới hạn kiến thức."));
body.push(h2("1.3. Đối tượng, phạm vi và điều kiện"));
body.push(bullet("**Đối tượng:** các hàm C/C++ đơn lẻ trong những dự án mã nguồn mở."));
body.push(bullet("**Chỉ dùng mã nguồn:** mô hình chỉ thấy thân hàm (một số thử nghiệm có ghi rõ việc bổ sung mã trong cùng tệp). Bản vá chỉ dùng để tạo nhãn và chấm điểm; thông điệp commit, mô tả CVE và mã CWE không bao giờ được đưa vào mô hình."));
body.push(bullet("**Ngoài phạm vi:** phân tích động (biên dịch, chạy với ASan), phân tích toàn chương trình, và việc tự động sửa lỗi như một sản phẩm hoàn chỉnh."));
body.push(h2("1.4. Đóng góp chính"));
body.push(num("**Đạt mục tiêu định vị dòng lỗi** với một mô hình nhỏ (ModernBERT-base); kết quả duy trì trên dữ liệu chưa dùng để huấn luyện, và xử lý được cả những hàm dài bị LineVul cắt mất phần chứa lỗi.", 1));
body.push(num("**Chỉ ra điểm nghẽn ở mức hàm:** mô hình nhận ra phiên bản nào đã được vá khi được xem cả hai (92,9–95,8%, kể cả khi bản đã vá ngắn hơn; khoảng một nửa khả năng này dựa vào tên gọi và chú thích), nhưng không tự tìm ra phần còn thiếu khi chỉ có một hàm.", 1));
body.push(num("**Đề xuất một cách đặt câu hỏi cho tín hiệu thật trên dữ liệu mới:** yêu cầu mô hình sửa lỗi thay vì hỏi có hay không, đạt +11,7 so với +2,1 trên cùng mô hình và cùng tập cặp (chưa đạt ngưỡng +14).", 1));
body.push(num("**Về phương pháp đánh giá:** kết hợp đối chứng độ dài, bộ cặp vá sau mốc giới hạn kiến thức và ngưỡng đạt đặt trước khi chạy. Nếu thiếu một trong ba yếu tố này, kết quả ở mức hàm chưa đủ tin cậy.", 1));
body.push(h2("1.5. Bố cục báo cáo"));
body.push(p("Phần còn lại của báo cáo gồm bốn chương. Chương 2 trình bày mô hình LineVul, các mô hình và kỹ thuật được sử dụng, dữ liệu và phương pháp đánh giá. Chương 3 trình bày quá trình tái hiện LineVul, bảy vấn đề phát hiện được, lý do tách thành hai bài toán và tổng quan các thử nghiệm. Chương 4 trình bày kết quả ở mức dòng, các hướng tiếp cận ở mức hàm đã dừng, điểm nghẽn tìm được và kết quả cuối cùng. Chương 5 tổng kết, nêu các hạn chế và hướng phát triển. Phần phụ lục ghi lại nhật ký thực hiện, chi phí tính toán và cách chạy lại mã nguồn."));

// ------------------------------------------------------------------ Chương 2
body.push(h1("CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ DỮ LIỆU"));
body.push(h2("2.1. Mô hình LineVul"));
body.push(p("LineVul [1] (Fu và Tantithamthavorn, MSR 2022) là mô hình phát hiện lỗ hổng theo dòng cho mã C/C++, gồm hai thành phần:"));
body.push(bullet("**Mức hàm:** CodeBERT [5] đọc tối đa 512 token của hàm và được huấn luyện với nhãn “có lỗi / không có lỗi” trên bộ dữ liệu Big-Vul [3]."));
body.push(bullet("**Mức dòng:** không dùng nhãn theo dòng khi huấn luyện. Thay vào đó, các dòng được xếp hạng dựa trên trọng số chú ý của chính bộ phân loại hàm, và người kiểm tra sẽ xem các dòng có điểm cao trước."));
body.push(p("Đồ án kế thừa hai câu hỏi của LineVul nhưng kiểm chứng lại từng giả định: mô hình có đọc được toàn bộ hàm hay không, các chỉ số có đo đúng điều cần đo hay không, và điểm theo dòng có nhất thiết phải gắn với kết quả phân loại hàm hay không."));
body.push(h2("2.2. Các mô hình và kỹ thuật được sử dụng"));
body.push(bullet("**Bộ mã hoá (encoder) cho mã nguồn:** CodeBERT [5] (tối đa 512 token, dùng ở exp1–exp3) và ModernBERT-base [6], một bộ mã hoá thế hệ mới hỗ trợ ngữ cảnh dài. Đồ án dùng ModernBERT với cửa sổ 2048 token để học nhãn theo từng dòng."));
body.push(bullet("**Mô hình ngôn ngữ lớn sinh văn bản:** Qwen3.5-9B (5b), OpenVul-Qwen3-4B [11] (5c, 5d), Qwen2.5-Coder-7B [8] (5e, 5f) và Qwen3.8-27B lượng tử hoá 4-bit [9] (5m–5o). Mô hình được hỏi theo hai cách: hỏi trực tiếp (trả lời ngay) hoặc hỏi có suy luận (suy luận từng bước rồi mới trả lời)."));
body.push(bullet("**Huấn luyện bổ sung trên mô hình lớn:** huấn luyện probe (tuyến tính hoặc mạng MLP nhỏ) trên biểu diễn của mô hình giữ nguyên trọng số (5e), và tinh chỉnh bằng LoRA [7] (5f)."));
body.push(bullet("**Chạy mô hình 27B trên một GPU L4 của Colab:** dùng trọng số lượng tử hoá 4-bit (INT4) và thư viện vLLM [10]."));
body.push(bullet("**Công cụ phân tích tĩnh:** Cppcheck và Semgrep OSS [12], dùng ở 5l."));
body.push(bullet("**Các phương pháp đối chứng đơn giản:** quy tắc độ dài (“bản ngắn hơn là bản lỗi”), chọn dòng dài nhất, chọn dòng ngẫu nhiên, và TF-IDF kết hợp hồi quy logistic (5k)."));
body.push(h2("2.3. Dữ liệu"));
body.push(capBang("2.1", "Các bộ dữ liệu dùng trong đồ án"));
body.push(tbl([2300, 6772], [
  ["Bộ dữ liệu", "Nội dung và vai trò"],
  ["PrimeVul [2]", "Bộ dữ liệu chuẩn chính, gồm 564 cặp kiểm thử (bản lỗi, bản đã vá) và 25.911 hàm trên toàn tập kiểm thử. Tập huấn luyện (train) dùng để huấn luyện mô hình, tập kiểm định (valid) để chọn mô hình, tập kiểm thử (test) để đánh giá."],
  ["SecVulEval [4]", "25.440 hàm và 10.024 cặp bản lỗi – bản đã vá; 100% câu lệnh lỗi được gán nhãn đều tìm thấy trong thân hàm. Dùng để đối chiếu nhãn theo dòng và đánh giá trên các dự án chưa xuất hiện khi huấn luyện. Do trùng một phần với PrimeVul, bộ này cần được lọc trước khi sử dụng."],
  ["148 cặp tự thu thập", "Các cặp lấy từ commit vá CVE: 90 cặp vá sau mốc giới hạn kiến thức 06/2026 (45 cặp từ nhân Linux, ký hiệu e5_post; 45 cặp từ các dự án C/C++ khác, ký hiệu e7_post) và 58 cặp vá trước mốc làm đối chứng. Dùng để kiểm tra mô hình tự phát hiện lỗi hay nhớ lại bản vá."],
  ["145 cặp e7_post bổ sung (ext)", "Đợt thu thập mở rộng (commit từ 08 đến 11/2026) theo cùng quy tắc chọn; sau khi kiểm tra tự động, loại 19/164 cặp trùng hàm. Không có cấu hình nào được chọn dựa trên bộ này, và kết quả trên bộ này được giữ riêng cho đến lần chấm cuối (5o), nên đây là phép kiểm tra độc lập."],
], { firstColBold: true }));
body.push(nguon("Nguồn: experiments/exp4_secvuleval/README.md; thử nghiệm 5g; 5m results/e1_inputs/ext_check.json."));
body.push(h2("2.4. Phương pháp đánh giá"));
body.push(bullet("**Net** bằng tỉ lệ cặp mà mô hình đúng ở cả hai phiên bản trừ tỉ lệ cặp mà mô hình sai ngược ở cả hai (Net bằng 0 tương đương tung đồng xu). **Net@med** dùng trung vị điểm số của nhóm làm ngưỡng. Ngưỡng đạt gốc của đồ án ở mức hàm là Net ≥ +14 trên 564 cặp PrimeVul, kèm theo bốn điều kiện khác (docs/DINH_HUONG.md, mục 1). Các bước cuối (5m–5o) dùng ngưỡng Net@med ≥ +14 trên các cặp mới e7_post; các bước này chưa được đánh giá trên PrimeVul."));
body.push(bullet("**Hunk±2 Top-k** (mức dòng): trong k dòng được gợi ý, có ít nhất một dòng cách dòng bị sửa không quá 2 dòng. **Exact Top-k:** có ít nhất một dòng trùng đúng dòng bị sửa."));
body.push(bullet("**Đối chứng được xử lý như mô hình:** ở mức dòng, mô hình được so với cách chọn dòng dài nhất và chọn dòng ngẫu nhiên sau cùng một bước chọn vùng (NMS); ở mức hàm, mô hình được so với quy tắc “bản ngắn hơn là bản lỗi” trên cùng các cặp."));
body.push(bullet("**Khoảng tin cậy 95%** được ước lượng bằng bootstrap trên các cặp. Khi so sánh hai cách làm, đồ án dùng hiệu số trên cùng các cặp; nếu khoảng tin cậy chứa 0 thì kết luận là “chưa phân biệt được”. Tập kiểm thử không được dùng cho bất kỳ lựa chọn nào."));
body.push(p("Định nghĩa đầy đủ của các chỉ số nằm ở Bảng thuật ngữ và trong tệp docs/BO_DO.md của kho mã."));

// ------------------------------------------------------------------ Chương 3
body.push(h1("CHƯƠNG 3. PHÂN TÍCH VẤN ĐỀ VÀ HƯỚNG TIẾP CẬN"));
body.push(h2("3.1. Tái hiện LineVul và các vấn đề phát hiện được"));
body.push(p("Bước đầu tiên là chạy lại checkpoint LineVul gốc trên PrimeVul mà không huấn luyện lại (exp1), sau đó thử các cách đưa hàm dài vào mô hình (exp2) và huấn luyện lại trên PrimeVul (exp3). Bảng 3.1 tóm tắt các vấn đề phát hiện được trong suốt quá trình thực hiện; mỗi vấn đề đều dẫn đến một thay đổi trong cách làm."));
body.push(capBang("3.1", "Bảy vấn đề phát hiện được và thay đổi tương ứng"));
body.push(tbl([1900, 4072, 3100], [
  ["Vấn đề", "Bằng chứng", "Thay đổi trong cách làm"],
  ["V1. Giới hạn 512 token", "Chỉ 43,4% dòng lỗi nằm trong 512 token đầu. Với 132 hàm dài bị cắt mất toàn bộ dòng lỗi, Exact Top-10 bằng 0,0% (exp1).", "Dùng cửa sổ trượt; mô hình định vị dòng đọc 2048 token mỗi cửa sổ (exp2, 5a)."],
  ["V2. Không khái quát hoá được từ Big-Vul sang PrimeVul", "Trên 564 cặp: chỉ 7 cặp đúng cả hai phiên bản, 6 cặp sai ngược; ROC-AUC 0,73 (exp1).", "Huấn luyện lại trên PrimeVul; đánh giá trên các dự án chưa xuất hiện khi huấn luyện."],
  ["V3. Lối tắt độ dài", "Bản đã vá dài hơn bản lỗi ở 86,97% số cặp kiểm thử. Quy tắc chỉ đếm số ký tự đạt ROC-AUC 0,8121, VD-S 94,10% (5g). Mô hình huấn luyện lại đạt ROC-AUC 0,83, trong khi hồi quy chỉ dùng độ dài đạt 0,813 (exp3).", "Mọi bảng kết quả đều có đối chứng độ dài; chỉ số chính được tính trên cặp (Net)."],
  ["V4. Chỉ số trên toàn tập dễ gây hiểu nhầm", "VD-S theo script gốc chọn ngưỡng ngay trên tập kiểm thử; ROC-AUC và F1 bị độ dài hàm chi phối (exp1, exp3).", "Dùng Net, Net@med trên cặp; ngưỡng được chọn trên tập kiểm định."],
  ["V5. Mô hình nhớ bản vá", "Cùng một LLM mạnh, cùng nguồn dữ liệu nhân Linux: +75,6 trên các cặp vá trước mốc giới hạn kiến thức, nhưng chỉ +6,7 đến +20,0 trên các cặp vá sau mốc (5g, Hình 3.1).", "Tự thu thập các cặp vá sau mốc; mọi mô hình đã tiền huấn luyện đều phải được kiểm tra trên các cặp này."],
  ["V6. Rò rỉ dữ liệu", "SecVulEval trùng 481/1.128 hàm thuộc các cặp kiểm thử của PrimeVul (exp4); OpenVul-GRPO bị rò rỉ 168/564 cặp kiểm thử (5d).", "Lọc trùng trước khi huấn luyện; báo cáo riêng phần dữ liệu sạch."],
  ["V7. Thiếu nhãn theo dòng", "37% hàm lỗi của PrimeVul không có nhãn theo dòng vì bản vá chỉ thêm dòng mới (SecVulEval: 7,5%) (exp4).", "Báo cáo riêng nhóm “bản vá chỉ thêm dòng” khi đánh giá mức dòng."],
], { firstColBold: true }));
body.push(nguon("Nguồn: experiments/RESULTS.md, exp4 README, 5d, 5g."));
body.push(figure("h3_nho_hay_doc.png", 500, 258));
body.push(capHinh("3.1", "Đánh giá mù bằng LLM mạnh: điểm cao trên các cặp vá trước mốc phần lớn do mô hình nhớ bản vá"));
body.push(nguon("Mô hình Fable 5.2 (mốc giới hạn kiến thức 06/2026); Net tính theo câu trả lời có/không của chính mô hình. Chỉ nhóm nhân Linux có cặp vá trước mốc. Khoảng giá trị thể hiện hai đợt chấm. Nguồn: thử nghiệm 5g."));
body.push(p("Hình 3.1 cho thấy vì sao không thể tin hoàn toàn vào số liệu trên dữ liệu cũ. Với cùng nguồn nhân Linux và cùng quy tắc chọn cặp, điểm trên các cặp vá trước mốc (+75,6) cao hơn hẳn so với các cặp vá sau mốc (+6,7 đến +20,0), nghĩa là phần lớn điểm số đến từ việc nhớ. Ở các dự án C/C++ khác (chỉ có nhóm vá sau mốc), LLM mạnh đạt +37,8 đến +44,4 dù chỉ đọc thân hàm. Lý do nhóm nhân Linux đạt điểm thấp hơn hiện vẫn là giả thuyết: có thể thông tin cần thiết để nhận ra lỗi nằm ngoài hàm."));

body.push(h2("3.2. Lý do tách thành hai bài toán: mức dòng và mức hàm"));
body.push(figure("h5_tach_hai_phan.png", 600, 326));
body.push(capHinh("3.2", "LineVul gộp hai nhiệm vụ trong một mô hình, còn đồ án tách thành hai bài toán riêng"));
body.push(p("Trong LineVul, điểm theo dòng chính là trọng số chú ý của bộ phân loại hàm. Khi hàm dài bị cắt, điểm theo dòng cũng mất theo: với 132 hàm dài, LineVul không nhìn thấy dòng lỗi nào (V1). Đồ án chưa kiểm chứng riêng việc điểm theo dòng có bị ảnh hưởng hay không khi bộ phân loại dự đoán sai hoặc học lối tắt độ dài. Đồ án tách hai nhiệm vụ vì chúng khác nhau ở mọi khâu (Bảng 3.2)."));
body.push(capBang("3.2", "Hai bài toán khác nhau ở mọi khâu"));
body.push(tbl([1900, 3586, 3586], [
  ["Khâu", "Mức dòng", "Mức hàm"],
  ["Câu hỏi", "Nếu hàm có lỗi, nên xem dòng nào trước?", "Hàm này có lỗ hổng hay không?"],
  ["Nhãn huấn luyện", "Các dòng bị bản vá sửa hoặc xoá", "Cặp bản lỗi – bản đã vá của cùng một hàm"],
  ["Lối tắt cần ngăn", "Dòng dài, dòng “trông nguy hiểm”", "Độ dài hàm; việc nhớ bản vá"],
  ["Đối chứng", "Chọn dòng dài nhất, chọn ngẫu nhiên (cùng NMS)", "Quy tắc độ dài; các cặp vá sau mốc"],
  ["Chỉ số", "Hunk±2 Top-k, Exact Top-k", "Net, Net@med trên cặp"],
  ["Mục đích sử dụng", "Chỉ vị trí cho người kiểm tra", "Lọc ra các hàm cần kiểm tra"],
], { firstColBold: true }));
body.push(p("Ba kết quả thực nghiệm sau đây ủng hộ việc tách hai bài toán:"));
body.push(bullet("**Học nhãn theo dòng giúp định vị tốt** (mục 4.1), nhưng **chính điểm theo dòng đó không dùng được để phát hiện ở mức hàm**: khi lấy điểm dòng cao nhất làm điểm của hàm, bản lỗi chỉ được xếp trên bản đã vá ở 47,6% số cặp, Net +0,5 [−0,2; +1,4] (5a). Một cách giải thích hợp lý, dù chưa được kiểm chứng riêng, là mô hình định vị dòng học được “những chỗ thường có lỗi”, mà những chỗ này xuất hiện ở cả hai phiên bản."));
body.push(bullet("**Gợi ý dòng không giúp phát hiện ở mức hàm:** gợi ý từ ModernBERT giúp LLM 9B chỉ ra đúng dòng lỗi nhiều hơn so với gợi ý ngẫu nhiên (41,0% so với 29,5%, chưa có khoảng tin cậy), nhưng Net ở mức hàm không thay đổi: hiệu số là 0,00 [−6,74; +6,91] (5b)."));
body.push(bullet("**Mô hình học phân loại hàm không định vị dòng tốt hơn:** Qwen2.5-Coder-7B tinh chỉnh bằng LoRA ở 5f đạt 52,4% (dùng trọng số chú ý) và 45,9% (che từng dòng) theo Hunk±2 Top-3, không hơn mô hình ModernBERT nhỏ (56,3%) trên cùng 357 hàm (chưa có khoảng tin cậy cho hiệu số); việc kết hợp hai mô hình cũng không cải thiện (54,9–55,7%)."));
body.push(p("Nhờ tách riêng, phần mức dòng đã đạt mục tiêu từ sớm (10/2026) và được giữ cố định, trong khi phần mức hàm tiếp tục được thử nghiệm với nhiều hướng khác nhau mà không ảnh hưởng đến kết quả mức dòng."));

body.push(h2("3.3. Quy trình thử nghiệm"));
body.push(p("Từ ngày 22/11/2026, mọi thử nghiệm đều tuân theo cùng một quy trình, được ghi trong tài liệu định hướng của kho mã (docs/DINH_HUONG.md). Trước khi chạy, câu hỏi nghiên cứu được viết ra, còn ngưỡng đạt và điều kiện dừng được ấn định bằng con số cụ thể. Sau đó, đồ án chạy thử ở quy mô nhỏ để kiểm tra kỹ thuật rồi mới chạy đầy đủ. Khi có kết quả, tài liệu định hướng được cập nhật trước khi chuyển sang bước tiếp theo. Ngưỡng không được thay đổi sau khi đã xem kết quả; nếu không đạt, hướng tiếp cận đó được dừng lại thay vì thử thêm “một biến thể nữa”. Các thử nghiệm trước đó (exp1–exp4, 5a–5d) mang tính khảo sát nên có ít điều kiện đặt trước hơn."));
body.push(h2("3.4. Tổng quan các thử nghiệm"));
body.push(p("Bảng 3.3 liệt kê toàn bộ các thử nghiệm theo thứ tự thời gian. Cột cuối cùng phân loại kết quả: dấu + là kết quả dương (đạt mục tiêu đặt ra), − là kết quả âm (không đạt), ! là phát hiện về phương pháp đánh giá hoặc về nguyên nhân, và ? là chưa đủ cơ sở kết luận."));
body.push(capBang("3.3", "Tổng quan các thử nghiệm"));
body.push(tbl([760, 2700, 4852, 760], [
  ["Mã", "Câu hỏi", "Kết quả chính", ""],
  ["exp1", "LineVul gốc (huấn luyện trên Big-Vul) hoạt động thế nào trên PrimeVul?", "Chỉ 43,4% dòng lỗi nằm trong 512 token đầu. Trên 564 cặp: 7 cặp đúng cả hai phiên bản, 6 cặp sai ngược; ROC-AUC trên toàn tập 0,73.", "−"],
  ["exp2", "Thay đổi cách đưa hàm dài vào mô hình (đầu–đuôi, cửa sổ trượt, lọc dòng)?", "Với cửa sổ trượt, mô hình thấy 100% dòng lỗi, Top-10 theo dòng tăng từ 44,3% lên 50,7%; tỉ lệ xếp đúng cặp vẫn chỉ 47–51%.", "+/−"],
  ["exp3", "Huấn luyện lại trên PrimeVul?", "ROC-AUC 0,83, nhưng hồi quy **chỉ dùng độ dài** cũng đạt 0,813. Tỉ lệ xếp đúng cặp 39–46%. Phát hiện lối tắt độ dài.", "!"],
  ["exp4", "SecVulEval có dùng được cho nhãn theo dòng không?", "Tìm lại được 100% câu lệnh được gán nhãn; trùng 481/1.128 hàm thuộc các cặp kiểm thử của PrimeVul nên cần lọc.", "+"],
  ["5a", "Học nhãn theo từng dòng (ModernBERT, cửa sổ trượt 2048 token)?", "**Mức dòng: đạt**, Hunk±2 Top-3 56,3% so với 42,9% / 42,8%. Mức hàm: không đạt, Net +0,5.", "+"],
  ["5b", "LLM 9B có gợi ý dòng và ngữ cảnh kho mã?", "Net từ +4,4 đến +6,6. Hiệu số giữa gợi ý thật và gợi ý ngẫu nhiên: 0,00 [−6,74; +6,91].", "−"],
  ["5c", "Mô hình công khai OpenVul-Qwen3-4B?", "Net@t0 +9,40 [+5,14; +13,83], dưới ngưỡng đạt.", "−"],
  ["5d", "Kiểm tra rò rỉ và quy trình prompt mới (OpenVul-GRPO)?", "Rò rỉ 168/564 cặp kiểm thử; dừng sớm.", "!"],
  ["5e", "Probe trên Qwen2.5-Coder-7B giữ nguyên trọng số?", "Có khả năng phân biệt trong cặp (tỉ lệ xếp đúng sau khi khử ảnh hưởng độ dài là 78,8%), nhưng Net chỉ đạt +5 đến +7.", "−"],
  ["5f", "Tinh chỉnh LoRA theo cặp trên mô hình 7B?", "Net@med +1,1 (ngưỡng đạt +14).", "−"],
  ["5g", "Đánh giá mù bằng LLM mạnh: mô hình tự phát hiện hay nhớ lại?", "Cặp vá trước mốc (nhân Linux) +75,6; sau mốc +6,7 đến +20,0 (nhân Linux) và +37,8 đến +44,4 (dự án khác).", "!"],
  ["5h", "Các mô hình hiện có đạt bao nhiêu trên 148 cặp tự thu thập?", "Trên 45 cặp e7_post: từ −2,2 đến +6,7.", "−"],
  ["5j, 5k", "Phán đoán cục bộ: chỉ xem cửa sổ quanh vị trí sửa?", "Dù biết đúng vị trí (lấy từ bản vá), ModernBERT chỉ đạt +16,19 / +15,66 / +13,88 trên tập kiểm định, không hơn TF-IDF (+17,44 / +16,01 / +15,66).", "−"],
  ["5l", "Công cụ phân tích tĩnh Cppcheck + Semgrep có cảnh báo đúng vị trí sửa không?", "Không hơn đặt cảnh báo ngẫu nhiên: −5,44 [−10,4; −0,8] trên 90 cặp vá sau mốc; −7,78 [−16,4; +0,3] trên e7_post.", "−"],
  ["5m", "Mô hình mã nguồn mở 27B 4-bit (vừa 15–20 GB), không huấn luyện thêm?", "Hỏi trực tiếp: +3,2 (190 cặp). Có suy luận: +33,3 rồi +15,6 trên cùng 45 cặp, và +2,1 trên 145 cặp mới.", "−"],
  ["Phân tích", "Thất bại do nhiễu, do cách kết hợp hay do năng lực của mô hình? (phân tích thống kê, không chạy lại mô hình)", "Nhiễu chỉ chiếm khoảng 20% phương sai; kết hợp nhiều mô hình không giữ được kết quả ngoài mẫu → nguyên nhân là năng lực.", "!"],
  ["5n", "Khi xem cả hai phiên bản, 27B có chỉ ra đúng bản lỗi không?", "**Có:** 92,9% (hỏi trực tiếp) và 95,8% (có suy luận) trên 190 cặp, quy tắc độ dài đạt 87,9%; 85,0% và 90,0% ở 20 cặp có bản đã vá ngắn hơn (quy tắc độ dài 0%).", "!"],
  ["5o", "Mô hình tự sửa một hàm rồi so sánh?", "+17,4 trên 190 cặp (đạt ngưỡng trên 190 cặp), nhưng **+11,7** trên 145 cặp giữ riêng để kiểm tra (dưới +14): vùng chưa kết luận. Khả năng phân biệt đến từ quyết định có sửa hay không.", "+/?"],
  ["5p", "Khi so sánh hai phiên bản, 27B nhận ra bản đã vá nhờ tên định danh (biến, hàm, chú thích) hay nhờ cấu trúc mã?", "Khoảng một nửa nhờ chữ: 92,9% (mã gốc) → 83,4% (đổi tên do dự án đặt) → 71,1% (bỏ thêm chú thích, chuỗi) → 70,5% (đổi cả tên thư viện). Khi chỉ còn cấu trúc, mô hình thua quy tắc độ dài (85,8%).", "!"],
], { align: [Cn, AlignmentType.LEFT, AlignmentType.LEFT, Cn] }));
body.push(nguon("Nguồn: docs/THU_NGHIEM.md và README của từng thử nghiệm."));

// ------------------------------------------------------------------ Chương 4
body.push(h1("CHƯƠNG 4. THỰC NGHIỆM VÀ KẾT QUẢ"));
body.push(h2("4.1. Mức dòng: giải pháp và kết quả dương"));
body.push(h3("4.1.1. Thiết kế"));
body.push(bullet("**Nhãn:** các dòng của bản lỗi bị bản vá xoá hoặc sửa được gán nhãn 1, các dòng còn lại gán nhãn 0 (tạo từ các cặp PrimeVul bằng thư viện difflib). Tập huấn luyện pv1 bổ sung 80.000 hàm không có lỗi."));
body.push(bullet("**Mô hình:** ModernBERT-base với cửa sổ trượt 2048 token để đọc được cả hàm dài; biểu diễn của các token trong một dòng được lấy trung bình để tính điểm cho dòng đó; hàm mất mát là BCE theo dòng. Mô hình cuối cùng là eval_pv1_best."));
body.push(bullet("**Hậu xử lý:** đưa các dòng không mang nội dung (dòng trống, dòng chỉ có chú thích, dòng chỉ có dấu ngoặc) xuống cuối, sau đó chọn vùng bằng NMS bán kính 3 dòng để k dòng được gợi ý rơi vào k vùng khác nhau. Bước này cũng được áp dụng cho các phương pháp đối chứng."));
body.push(h3("4.1.2. Kết quả"));
body.push(figure("h1_dinh_vi_dong.png", 595, 298));
body.push(capHinh("4.1", "Hunk±2 Top-3 của mô hình định vị dòng và hai phương pháp đối chứng sau cùng bước NMS"));
body.push(nguon("Tính trên các hàm có dòng bị sửa. Nguồn: 5a nms_hunk_rescore.md; 5j d0_report.md, mục 5 (nhóm changed)."));
body.push(capBang("4.1", "Kết quả định vị dòng trên 357 hàm lỗi có dòng bị sửa thuộc tập kiểm thử PrimeVul"));
body.push(tbl([3400, 2836, 2836], [
  ["Cách xếp hạng dòng", "Hunk±2 Top-1 / 3 / 5 / 10 (%)", "Exact Top-1 / 3 / 5 / 10 (%)"],
  ["**ModernBERT + NMS (đồ án)**", "**31,6 / 56,3 / 68,3 / 82,1**", "18,5 / 37,8 / 46,2 / 61,1"],
  ["Chọn dòng dài nhất + NMS", "18,5 / 42,9 / 58,3 / 75,1", "10,4 / 25,2 / 37,2 / 53,2"],
  ["Chọn ngẫu nhiên + NMS (trung bình 20 seed)", "19,5 / 42,8 / 55,7 / 72,7", "7,8 / 20,0 / 29,6 / 45,8"],
], { align: [AlignmentType.LEFT, Cn, Cn] }));
body.push(nguon("Nguồn: 5a results/nms_hunk_rescore/nms_hunk_rescore.md."));
body.push(bullet("**Mô hình vượt hai phương pháp đối chứng khoảng 13 điểm phần trăm** ở Top-1 và Top-3. Trung vị IFA (số dòng gợi ý sai phải đọc trước khi gặp vùng lỗi, tính theo Hunk±2) là 2 dòng."));
body.push(bullet("**Xử lý được các hàm dài bị LineVul cắt mất phần chứa lỗi:** với 132 hàm dài có toàn bộ dòng lỗi nằm ngoài 512 token đầu, LineVul đạt Exact Top-10 bằng 0,0%, và 28,8% khi được đọc theo cửa sổ trượt (exp2, không huấn luyện lại). Mô hình của đồ án đạt 40,9%, so với 30,3% (chọn dòng dài nhất) và 22,5% (chọn ngẫu nhiên) sau cùng bước NMS; theo Hunk±2 Top-10 là 62,9% so với 48,5% và 47,4%. Cần lưu ý rằng LineVul được huấn luyện trên Big-Vul, còn mô hình của đồ án được huấn luyện trên PrimeVul (nms_hunk_rescore.json, nhóm C)."));
body.push(bullet("**Duy trì trên dữ liệu chưa dùng để huấn luyện:** với 94 hàm có dòng bị sửa thuộc 148 cặp tự thu thập (90 cặp vá sau mốc, 58 cặp vá trước mốc; không cặp nào được dùng để huấn luyện), Hunk±2 Top-3 đạt 52,1% so với 36,2% (chọn dòng dài nhất) và 39,7% (chọn ngẫu nhiên). Nếu tính trên cả 148 cặp, kết quả là 52,0% so với 37,2% và 40,8%; trên toàn bộ 564 cặp PrimeVul với cùng cách tính là 52,7%. Các chênh lệch này chưa có khoảng tin cậy."));
body.push(bullet("**Mô hình nhỏ nhưng không kém mô hình 7B:** mô hình cỡ base chạy được trên máy phổ thông và không kém Qwen2.5-Coder-7B tinh chỉnh LoRA ở mức dòng (mục 3.2)."));
body.push(h3("4.1.3. Hạn chế"));
body.push(bullet("Nhóm bản vá chỉ thêm dòng khó hơn: Hunk±2 Top-3 đạt 46,4% so với 39,6–41,5% của hai phương pháp đối chứng; ở nhóm này, một quy tắc không cần học dựa trên các câu lệnh nguy hiểm đạt 47,3%, nhỉnh hơn mô hình."));
body.push(bullet("Mô hình cuối chỉ được huấn luyện với một seed; khoảng tin cậy cho hiệu số với đối chứng chưa được tính cho tất cả các bảng, nhất là trên 148 cặp tự thu thập."));

body.push(h2("4.2. Mức hàm: các hướng đã thử và kết quả âm"));
body.push(p("Ở mức hàm, đồ án lần lượt thử các hướng tiếp cận trong Bảng 4.2. Từ thử nghiệm 5e trở đi, mỗi hướng đều có ngưỡng đạt đặt trước; nếu không đạt, hướng đó được dừng lại."));
body.push(capBang("4.2", "Các hướng tiếp cận ở mức hàm đã dừng"));
body.push(tbl([3000, 3600, 2472], [
  ["Hướng tiếp cận", "Kết quả", "Lý do dừng"],
  ["Lấy điểm dòng cao nhất làm điểm của hàm (5a)", "Tỉ lệ xếp đúng cặp 47,6%, Net +0,5", "Điểm của hai phiên bản gần như bằng nhau"],
  ["Gợi ý dòng cho LLM 9B (5b)", "Hiệu số Net 0,00 [−6,74; +6,91]", "Không hơn gợi ý ngẫu nhiên"],
  ["Mô hình công khai OpenVul-4B (5c)", "Net@t0 +9,40", "Dưới ngưỡng đạt"],
  ["Probe và LoRA trên mô hình 7B (5e, 5f)", "Net từ +1 đến +7", "Điểm của hai phiên bản tương quan 0,87–0,99"],
  ["Phán đoán cục bộ quanh vị trí sửa (5k)", "+13,88 đến +16,19 trên tập kiểm định", "Không hơn TF-IDF; khi thêm các cửa sổ khác trong hàm, kết quả giảm còn +3,6 đến +5,5"],
  ["Công cụ phân tích tĩnh làm bước lọc (5l)", "Cảnh báo không trúng vị trí sửa nhiều hơn đặt ngẫu nhiên (−5,44 trên 90 cặp; −7,78 trên e7_post, khoảng tin cậy chứa 0)", "Rơi vào điều kiện dừng; bước xác minh bằng mô hình không được chạy"],
  ["Mô hình mã nguồn mở 27B 4-bit (5m)", "+2,1 đến +33,3 tuỳ lần chạy và tập cặp", "Không lặp lại được (Bảng 4.3)"],
]));
body.push(nguon("Nguồn: docs/THU_NGHIEM.md, mục “Hướng đã thử và đã đóng”."));
body.push(figure("h2_muc_ham_e7post.png", 595, 351));
body.push(capHinh("4.2", "Net@med trên 45 cặp mới ngoài nhân Linux (e7_post)"));
body.push(nguon("Xám: phương pháp không cần học; xanh: các mô hình của đồ án; cam: LLM mạnh (chỉ để tham chiếu, không chạy được trên máy 15–20 GB; Net tính theo câu trả lời có/không của chính mô hình, không phải Net@med). Nguồn: 5h, 5l, 5m, 5g."));
body.push(p("Hình 4.2 cho thấy khoảng cách lớn giữa các mô hình của đồ án (từ −2,2 đến +6,7) và LLM mạnh (+37,8 đến +44,4) trên cùng các cặp. Mô hình 27B có suy luận là trường hợp duy nhất vượt ngưỡng, nhưng khi kiểm tra lại thì kết quả không lặp lại được (Bảng 4.3)."));
body.push(capBang("4.3", "Mô hình Qwen3.8-27B 4-bit không huấn luyện thêm (5m): Net@med trên e7_post"));
body.push(tbl([3600, 1800, 1800, 1872], [
  ["Tập cặp e7_post", "Quy tắc độ dài", "27B hỏi trực tiếp", "27B có suy luận"],
  ["45 cặp gốc, lần chạy 1", "+2,2", "+6,7", "**+33,3** [+20,0; +46,7]"],
  ["45 cặp gốc, lần chạy 2", "+2,2", "–", "+15,6 [+0,0; +31,1]"],
  ["145 cặp mới", "+2,1", "+2,1", "**+2,1** [−4,8; +9,0]"],
  ["Gộp 190 cặp", "+2,1", "+3,2 [+0,5; +6,3]", "+6,3 [+0,0; +12,1]"],
], { align: [AlignmentType.LEFT, Cn, Cn, Cn] }));
body.push(nguon("Hai lần chạy chỉ xếp hai phiên bản theo cùng một thứ tự ở 28/45 cặp. Nguồn: 5m results/e1_report."));
body.push(p("Quy trình của đồ án yêu cầu lặp lại với seed thứ hai và kiểm tra trên tập lớn hơn trước khi đưa ra kết luận. Nhờ vậy, con số +33,3, dù có khoảng tin cậy trông rất thuyết phục, đã không bị báo cáo nhầm là đạt."));

body.push(h2("4.3. Điểm nghẽn và kết quả dương quan trọng nhất ở mức hàm"));
body.push(h3("4.3.1. Nguyên nhân không nằm ở nhiễu hay cách kết hợp"));
body.push(p("Phân tích thống kê trên các điểm số đã lưu (không cần chạy lại mô hình) cho thấy điểm của hai lần chạy mô hình 27B có hệ số tương quan 0,79–0,82 và nhiễu chỉ chiếm 19–22% phương sai; do đó, việc lấy trung bình nhiều lần trả lời chỉ tăng độ phân tách khoảng 12%. Việc kết hợp tuyến tính nhiều mô hình đạt +16,2 khi kiểm định chéo trên 148 cặp, nhưng chỉ còn −2,1 đến +4,8 trên 145 cặp mới. Như vậy, khả năng còn lại là mô hình thiếu năng lực ở một bước nào đó."));
body.push(h3("4.3.2. Mô hình nhận ra bản đã vá khi được xem cả hai phiên bản"));
body.push(p("Khi đưa cả hai phiên bản cạnh nhau và hỏi “phiên bản nào có lỗ hổng”, cùng mô hình 27B chỉ ra đúng bản lỗi ở **92,9%** [88,9; 96,3] số cặp khi hỏi trực tiếp (hỏi theo cả hai thứ tự để loại thiên lệch vị trí) và **95,8%** [92,6; 98,4] khi có suy luận (mỗi cặp hỏi một thứ tự, cân bằng giữa hai thứ tự), trên 190 cặp mới. Tuy nhiên, quy tắc “bản ngắn hơn là bản lỗi” cũng đạt 87,9% trên cùng các cặp, nên kết quả có ý nghĩa quyết định nằm ở 20 cặp có bản đã vá ngắn hơn: mô hình đạt 85,0% và 90,0%, trong khi quy tắc độ dài đạt 0%; sau khi khử ảnh hưởng độ dài, tỉ lệ xếp đúng là 92,4% và 95,8%. Điều này cho thấy mô hình không chỉ dựa vào độ dài. Mục 4.3.3 kiểm tra xem mô hình dựa vào đâu để nhận ra bản đã vá."));
body.push(p("Ngược lại, khi chấm từng hàm riêng lẻ, cùng mô hình chỉ xếp đúng 49,3% số cặp (có suy luận, 145 cặp mới). Như vậy, điểm yếu của mô hình là không tự tìm ra phần còn thiếu khi chỉ có một hàm: có hai bức tranh thì dễ tìm ra điểm khác nhau, còn khi chỉ có một bức tranh thì khó biết nó có bị vẽ sai hay không. Lưu ý rằng kết quả so sánh hai phiên bản chỉ là giới hạn trên, vì khi sử dụng thực tế không có bản đã vá để so sánh."));
body.push(h3("4.3.3. Mô hình nhận ra bản đã vá nhờ đâu?"));
body.push(p("Thử nghiệm 5p chấm lại phép so sánh hai phiên bản theo cách hỏi trực tiếp trên cùng 190 cặp, sau khi lần lượt áp dụng ba mức đổi tên chồng lên nhau: (1) đổi mọi tên do dự án đặt (biến, tham số, trường, hàm, macro) thành tên vô nghĩa; (2) bỏ thêm chú thích và thay mỗi chuỗi ký tự bằng một chuỗi giả; (3) đổi cả tên hàm thư viện chuẩn. Hai phiên bản của một cặp dùng chung một bảng đổi tên."));
body.push(figure("h7_doi_ten.png", 560, 311));
body.push(capHinh("4.3", "Tỉ lệ chỉ ra đúng bản lỗi khi so sánh hai phiên bản, sau từng mức đổi tên định danh"));
body.push(nguon("190 cặp mới e7_post, cách hỏi trực tiếp, một lần chạy; thanh dọc là khoảng tin cậy 95%. Nguồn: 5p results/e5_report/e5_report.md."));
body.push(p("Độ chính xác giảm từ 92,9% xuống 83,4% khi đổi tên do dự án đặt (giảm 9,5 điểm [5,3; 14,2]), xuống 71,1% khi bỏ thêm chú thích và chuỗi (giảm thêm 12,4 điểm [7,6; 17,4]), và gần như giữ nguyên ở 70,5% khi đổi thêm tên thư viện chuẩn (0,5 điểm [−3,4; 4,2]). Như vậy, khoảng một nửa phần vượt mức đoán ngẫu nhiên đến từ chữ: tên gọi, chú thích và chuỗi ký tự. Khi chỉ còn cấu trúc, mô hình thua quy tắc độ dài (85,8%) và chưa phân biệt được với quy tắc “bản có ít phép kiểm hơn là bản lỗi” (74,2%; hiệu −3,2 [−10,3; +3,7])."));
body.push(p("Cần lưu ý thêm hai điểm. Thứ nhất, ngay trên mã gốc, cách hỏi trực tiếp cũng chưa tách được khỏi quy tắc độ dài trên 190 cặp (hiệu +5,0 [−0,5; +10,3]); bằng chứng mô hình không chỉ dựa vào độ dài vẫn là 20 cặp có bản đã vá ngắn hơn. Thứ hai, ở 20 cặp này, độ chính xác vẫn ở mức 80,0–85,0% sau cả ba mức đổi tên (quy tắc độ dài đạt 12,5%), nhưng mẫu quá nhỏ nên con số này chỉ mang tính mô tả. Thử nghiệm chạy một lần và chưa tách được phần giảm do mất ngữ nghĩa với phần giảm do mã sau khi đổi tên trông lạ đối với mô hình."));
body.push(h3("4.3.4. Đổi cách hỏi: “hãy sửa lỗ hổng nếu có”"));
body.push(p("Ở cách làm này, mô hình chỉ được xem một hàm (đúng với điều kiện sử dụng thực tế) và được yêu cầu viết lại hàm với thay đổi nhỏ nhất để sửa lỗ hổng, hoặc giữ nguyên nếu hàm không có lỗ hổng. Sau đó, hàm gốc được so sánh với bản sửa bằng chính bộ so sánh hỏi trực tiếp ở mục 4.3.2. Hai phiên bản của một cặp luôn được chấm riêng rẽ."));
body.push(figure("h4_cach_hoi_27b.png", 595, 225));
body.push(capHinh("4.4", "Cùng mô hình 27B trên 145 cặp mới giữ riêng để kiểm tra: cách đặt câu hỏi quyết định kết quả"));
body.push(nguon("Nguồn: 5m results/e1_report/ext/report.md; 5o results/e4_report/e7_post_ext145.md."));
body.push(capBang("4.4", "Kết quả “tự sửa rồi so sánh” và các kiểm tra bổ sung (5o)"));
body.push(tbl([4300, 2300, 2472], [
  ["Phép đo", "Kết quả", "Ghi chú"],
  ["Net@med trên 145 cặp mới giữ riêng để kiểm tra", "**+11,7** [+4,8; +18,6]", "dưới ngưỡng +14"],
  ["Hiệu số so với cách hỏi có suy luận trên cùng các cặp", "+9,7 [+0,7; +18,6]", "khoảng tin cậy không chứa 0"],
  ["Trên 190 cặp (gồm 45 cặp chạy thử)", "+17,4 [+11,1; +24,2]", "45 cặp chạy thử cho kết quả lạc quan: +35,6"],
  ["Bỏ 65 cặp FFmpeg khỏi 145 cặp mới", "+15,0 [+5,0; +26,3]", "cách hỏi có suy luận trên cùng 80 cặp: +10,0"],
  ["Chỉ dùng thông tin “có sửa hay không” (bỏ bước so sánh)", "trùng khớp hoàn toàn ở mọi nhóm", "kiểm tra lại sau khi chạy (0 CU)"],
  ["Bộ so sánh kết luận hàm gốc là bản lỗi", "97,5% (với bản lỗi), 97,8% (với bản đã vá)", "gần như luôn cho rằng bản tự sửa an toàn hơn"],
  ["Tỉ lệ hàm bị sửa", "41,6% bản lỗi, 24,2% bản đã vá", "62,0% số bản lỗi bị sửa có vị trí sửa cách vùng sửa thật không quá 2 dòng; chưa có đối chứng"],
]));
body.push(nguon("Nguồn: 5o README; results/e4_report/e4_summary.json."));
body.push(bullet("**Cơ chế thực tế khác với dự kiến:** khả năng phân biệt không đến từ bước so sánh mà đến từ **quyết định sửa hay giữ nguyên** của mô hình. Bộ so sánh này đạt 92,9% khi so với bản đã vá thật, nhưng năng lực đó không còn khi so với bản do chính mô hình viết ra. Khi bỏ các cặp FFmpeg, kết quả vẫn duy trì (+15,0); tuy nhiên, cách hỏi có suy luận trên cùng các cặp cũng tăng lên +10,0."));
body.push(bullet("**Tín hiệu đầu tiên ở mức hàm duy trì được trên dữ liệu mới:** +11,7 trên 145 cặp giữ riêng để kiểm tra, khoảng tin cậy nằm hoàn toàn trên 0, cao hơn cách hỏi “hàm có lỗ hổng không” (+2,1) và quy tắc độ dài (+2,1) trên cùng các cặp. Để so sánh, trên 45 cặp e7_post, bốn mô hình được đánh giá trước đó của đồ án chỉ đạt từ −2,2 đến +6,7, còn kết quả +33,3 của mô hình 27B có suy luận không lặp lại được (Bảng 4.3)."));
body.push(bullet("**Chưa đạt ngưỡng +14,** vì vậy theo quy tắc đặt trước, kết quả được xếp vào vùng chưa kết luận và không được xem là đạt."));
body.push(bullet("**Hai hướng cải thiện:** vì điểm số thực chất chỉ là “có sửa / không sửa”, Net@med đúng bằng tỉ lệ sửa bản lỗi trừ đi tỉ lệ sửa bản đã vá: 41,6 − 24,2 ≈ +17,4 trên 190 cặp (đây là một đẳng thức, không phải một mô hình ước lượng từ số liệu). Nếu chỉ một tỉ lệ thay đổi trong khi tỉ lệ còn lại giữ nguyên (giả định, chưa kiểm chứng), việc giảm tỉ lệ sửa nhầm bản đã vá xuống 10% sẽ cho khoảng +32, còn tăng tỉ lệ sửa bản lỗi lên 60% sẽ cho khoảng +36."));

body.push(h2("4.4. Kết quả cuối cùng"));
body.push(capBang("4.5", "Kết quả cuối cùng của đồ án"));
body.push(tbl([1800, 2700, 3072, 1500], [
  ["Bài toán", "Cách làm cuối cùng", "Kết quả", "Ngưỡng đạt"],
  ["Mức dòng", "ModernBERT-base học nhãn theo dòng, cửa sổ trượt 2048 token, NMS", "Hunk±2 Top-3 56,3% so với 42,9% / 42,8% (PrimeVul); 52,1% so với 36,2% / 39,7% (94 hàm thuộc 148 cặp tự thu thập)", "**Đạt**"],
  ["Mức hàm (máy 15–20 GB, chỉ thân hàm)", "Qwen3.8-27B 4-bit: tự sửa rồi so sánh (điểm trùng với việc có sửa hay không)", "Net@med +11,7 [+4,8; +18,6] trên 145 cặp mới giữ riêng để kiểm tra; +17,4 trên 190 cặp", "Chưa đạt (chưa kết luận)"],
  ["Mức hàm khi có bản đã vá để so sánh", "27B so sánh hai phiên bản đặt cạnh nhau", "92,9–95,8% số cặp chỉ ra đúng bản lỗi (quy tắc độ dài 87,9%); 85,0–90,0% khi bản đã vá ngắn hơn; khoảng một nửa nhờ tên gọi và chú thích", "Chỉ là giới hạn trên"],
], { firstColBold: true, align: [AlignmentType.LEFT, AlignmentType.LEFT, AlignmentType.LEFT, Cn] }));
body.push(nguon("Nguồn: 5a, 5j, 5n, 5o."));
body.push(figure("h6_he_thong_cuoi.png", 600, 268));
body.push(capHinh("4.5", "Quy trình đề xuất kết hợp hai khâu để hỗ trợ kiểm tra mã"));
body.push(nguon("Hai khâu được đánh giá riêng; toàn bộ chuỗi kết hợp chưa được đánh giá."));
body.push(p("Hình 4.5 mô tả cách sử dụng đề xuất: mô hình 27B quyết định hàm nào đáng nghi (là hàm mà mô hình chọn sửa; việc dùng trực tiếp thông tin này mới là đề xuất, chưa được thử riêng), sau đó mô hình định vị dòng chỉ ra ba vùng để người kiểm tra ưu tiên xem. Bản sửa của mô hình 27B cũng có thể đóng vai trò gợi ý vị trí (62,0% số bản lỗi bị sửa có vị trí sửa gần vùng sửa thật), nhưng con số này chưa được đối chứng với cách sửa ngẫu nhiên."));

// ------------------------------------------------------------------ Chương 5
body.push(h1("CHƯƠNG 5. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN"));
body.push(h2("5.1. Kết luận"));
body.push(bullet("**Mức dòng đạt mục tiêu:** mô hình nhỏ học nhãn theo dòng chỉ ra đúng vùng lỗi tốt hơn các phương pháp đối chứng khoảng 13 điểm, duy trì kết quả trên dữ liệu chưa dùng để huấn luyện và chạy được trên máy phổ thông."));
body.push(bullet("**Mức hàm chưa được giải quyết** trong điều kiện chỉ dùng thân hàm và máy 15–20 GB. Đây là một kết quả âm nhưng đáng tin cậy, vì từ thử nghiệm 5e trở đi, mọi hướng tiếp cận đều có ngưỡng đặt trước và có đối chứng. Kết luận này được chốt ngày 12/12/2026, sau thử nghiệm cuối cùng (5p)."));
body.push(bullet("**Đã xác định được điểm nghẽn:** mô hình nhận ra phiên bản đã vá khi được xem cả hai, nhưng không tự tìm ra phần còn thiếu khi chỉ có một hàm. Khoảng một nửa khả năng nhận ra này dựa vào tên gọi, chú thích và chuỗi ký tự chứ không phải cấu trúc mã."));
body.push(bullet("**Hướng triển vọng nhất** là yêu cầu mô hình “sửa lỗ hổng nếu có”: đạt +11,7 trên 145 cặp mới; tuy chưa đạt ngưỡng +14, đây là tín hiệu đầu tiên ở mức hàm duy trì được trên dữ liệu mới."));
body.push(bullet("**Về phương pháp đánh giá,** đối chứng độ dài và bộ cặp vá sau mốc giới hạn kiến thức là điều kiện tối thiểu để có thể tin vào một kết quả ở mức hàm."));
body.push(h2("5.2. Hạn chế và những điểm chưa kiểm chứng"));
body.push(bullet("Bộ cặp vá sau mốc còn nhỏ: 90 cặp ban đầu và 145 cặp bổ sung, lại tập trung ở một số dự án (65/145 cặp bổ sung thuộc FFmpeg)."));
body.push(bullet("Nhiều thử nghiệm chỉ chạy một lần với một seed do giới hạn ngân sách tính toán (Colab)."));
body.push(bullet("Cách “tự sửa rồi so sánh” mới được thử với một mẫu câu hỏi, một lần lấy mẫu, nhiệt độ 0; nhóm cặp có bản đã vá ngắn hơn chỉ gồm 20 cặp (+20,0 [−5,0; +45,0], chưa phân biệt được)."));
body.push(bullet("Chưa kiểm tra cách “tự sửa rồi so sánh” trên mã đã đổi tên định danh, nên chưa biết tín hiệu +11,7 có dựa vào tên gọi hay không."));
body.push(bullet("Quy trình kết hợp ở Hình 4.5 chưa được đánh giá trọn vẹn; hai khâu mới chỉ được đánh giá riêng."));
body.push(bullet("Các bước cuối ở mức hàm (5m–5o) chỉ được đánh giá trên các cặp mới ngoài nhân Linux, với ngưỡng Net@med ≥ +14; chưa được đánh giá theo năm điều kiện gốc trên 564 cặp PrimeVul và chưa đánh giá trên nhóm nhân Linux."));
body.push(bullet("Net của LLM mạnh (Hình 3.1, Hình 4.2) được tính theo câu trả lời có/không của chính mô hình, không cùng cách tính với Net@med của các mô hình khác."));
body.push(bullet("Chưa thử nghiệm có hệ thống việc bổ sung ngữ cảnh ngoài hàm (hai đợt chấm trước đó cho kết quả trái ngược nhau); kết quả với các lỗi trong nhân Linux vẫn thấp."));
body.push(bullet("Công cụ phân tích tĩnh mới được thử với Cppcheck và Semgrep OSS theo một cấu hình; chưa thử CodeQL (đòi hỏi phải biên dịch được dự án)."));
body.push(bullet("Mô hình định vị dòng chưa có kết quả với nhiều seed; ở nhóm bản vá chỉ thêm dòng, mô hình chưa tốt hơn quy tắc không cần học."));
body.push(h2("5.3. Hướng phát triển"));
body.push(p("Hướng dùng mô hình 27B đã được chốt dừng ngày 12/12/2026. Các hướng dưới đây là đề xuất nếu đề tài được tiếp tục sau đồ án:"));
body.push(num("**Dùng trực tiếp quyết định sửa, bỏ bước so sánh:** yêu cầu mô hình trả về bản vá ngắn hoặc câu trả lời “không cần sửa”; cách này tiết kiệm hơn nhiều so với việc viết lại toàn bộ hàm.", 2));
body.push(num("**Giảm tỉ lệ sửa nhầm bản đã vá:** yêu cầu mô hình nêu rõ lỗ hổng trước khi sửa, và chỉ tính là “có sửa” khi thay đổi chạm đến câu lệnh nguy hiểm.", 2));
body.push(num("**Tăng tỉ lệ sửa đúng bản lỗi:** đưa ba vùng đáng nghi nhất do mô hình định vị dòng chỉ ra vào câu hỏi yêu cầu sửa.", 2));
body.push(num("**Củng cố kết quả:** kiểm tra cách tự sửa rồi so sánh trên mã đã đổi tên định danh; lặp lại với nhiều seed, đánh giá trên PrimeVul và nhóm nhân Linux, đồng thời thu thập thêm các cặp vá sau mốc từ nhiều dự án hơn (cần khoảng 264–363 cặp để phân biệt được chênh lệch +10 với lực kiểm định (power) 80%).", 2));

// ------------------------------------------------------------------ tài liệu tham khảo
body.push(h1("TÀI LIỆU THAM KHẢO"));
const REFS = [
  "M. Fu and C. Tantithamthavorn, “LineVul: A Transformer-based Line-Level Vulnerability Prediction,” in Proc. 19th Int. Conf. on Mining Software Repositories (MSR), 2022.",
  "Y. Ding et al., “Vulnerability Detection with Code Language Models: How Far Are We?,” in Proc. 47th IEEE/ACM Int. Conf. on Software Engineering (ICSE), 2025. arXiv:2403.18624.",
  "J. Fan, Y. Li, S. Wang, and T. N. Nguyen, “A C/C++ Code Vulnerability Dataset with Code Changes and CVE Summaries,” in Proc. 17th Int. Conf. on Mining Software Repositories (MSR), 2020.",
  "“SecVulEval,” arXiv:2505.19828, 2025. Dữ liệu: Hugging Face, arag0rn/SecVulEval.",
  "Z. Feng et al., “CodeBERT: A Pre-Trained Model for Programming and Natural Languages,” in Findings of EMNLP, 2020.",
  "B. Warner et al., “Smarter, Better, Faster, Longer: A Modern Bidirectional Encoder for Fast, Memory Efficient, and Long Context Finetuning and Inference,” arXiv:2412.13663, 2024.",
  "E. J. Hu et al., “LoRA: Low-Rank Adaptation of Large Language Models,” in Proc. Int. Conf. on Learning Representations (ICLR), 2022.",
  "B. Hui et al., “Qwen2.5-Coder Technical Report,” arXiv:2409.12186, 2024.",
  "Qwen Team, “Qwen3.8-27B,” Hugging Face, https://huggingface.co/Qwen/Qwen3.8-27B, 2026; bản lượng tử hoá 4-bit RedHatAI/Qwen3.8-27B-INT4.",
  "W. Kwon et al., “Efficient Memory Management for Large Language Model Serving with PagedAttention,” in Proc. ACM Symp. on Operating Systems Principles (SOSP), 2023.",
  "“OpenVul,” arXiv:2602.14012, 2026.",
  "Cppcheck, https://cppcheck.sourceforge.io; Semgrep OSS, https://semgrep.dev.",
];
REFS.forEach((r, i) => body.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: LINE, after: 80 },
  indent: { left: 680, hanging: 680 }, children: [new TextRun(`[${i + 1}]\t`), ...runs(r)], tabStops: [{ type: TabStopType.LEFT, position: 680 }] })));

// ------------------------------------------------------------------ phụ lục
body.push(h1("PHỤ LỤC A. NHẬT KÝ THỰC HIỆN"));
body.push(capBang("A.1", "Nhật ký thực hiện"));
body.push(tbl([1800, 7272], [
  ["Thời gian", "Công việc và quyết định"],
  ["Trước 10/2026", "Nhận đề tài LineVul. exp1–exp4: tái hiện LineVul gốc trên PrimeVul; thử các cách đưa hàm dài vào mô hình; huấn luyện lại và phát hiện lối tắt độ dài; khảo sát bộ SecVulEval."],
  ["10/2026", "Tách thành hai bài toán. 5a: ModernBERT học nhãn theo dòng, trở thành mô hình định vị dòng chính. 5b: LLM 9B với gợi ý dòng (kết quả âm). 5c: OpenVul-4B (dưới ngưỡng đạt)."],
  ["20/11/2026", "5d: kiểm tra rò rỉ, dừng sớm. 5e: probe trên mô hình 7B giữ nguyên trọng số (đạt tiêu chí trên cặp, không đạt tiêu chí trên toàn tập)."],
  ["20–22/11/2026", "5f: tinh chỉnh LoRA theo cặp (không đạt 4/5 ngưỡng, dừng hướng này). 5g: đánh giá mù bằng LLM mạnh, xây dựng bộ cặp vá sau mốc giới hạn kiến thức."],
  ["22/11/2026", "Sắp xếp lại tài liệu, lập tài liệu định hướng (docs/DINH_HUONG.md). 5h: đánh giá các mô hình hiện có trên 148 cặp tự thu thập."],
  ["25/11/2026", "Dừng hướng chưng cất lập luận (dạy mô hình nhỏ bắt chước lập luận của mô hình lớn). 5j: đo độ bao phủ của cách phán đoán cục bộ. 5k: kiểm tra giới hạn trên, dừng ở tập kiểm định. Chuyển yêu cầu phần cứng sang máy 15–20 GB."],
  ["11/12/2026", "5l: công cụ phân tích tĩnh (dừng). 5m: mô hình 27B 4-bit, hai lần chạy và bộ 145 cặp mới (dừng). Phân tích toán học: nguyên nhân là năng lực, không phải nhiễu."],
  ["11–12/12/2026", "5n: so sánh hai phiên bản, 92,9–95,8%. 5o: tự sửa rồi so sánh, +11,7 trên 145 cặp mới; kiểm tra bổ sung cho thấy khả năng phân biệt đến từ quyết định sửa. 5p: đổi tên định danh, khoảng một nửa khả năng nhận ra bản đã vá nhờ chữ. Chốt kết luận cho hướng dùng mô hình 27B. Viết hướng dẫn triển khai docs/TRIEN_KHAI.md."],
], { firstColBold: true }));

body.push(h1("PHỤ LỤC B. CHI PHÍ TÍNH TOÁN (COLAB)"));
body.push(capBang("B.1", "Chi phí tính toán theo giai đoạn"));
body.push(tbl([4300, 1600, 3172], [
  ["Giai đoạn", "Compute unit", "Ghi chú"],
  ["5d–5f (20–21/11/2026)", "6,82", "chỉ tính các lượt có ghi lại; các lượt chạy cuối của 5f không được ghi lại"],
  ["5h – đánh giá trên 148 cặp tự thu thập", "3,61", "L4"],
  ["5i – chuẩn bị một phép thử (đã bỏ)", "0,01", "CPU"],
  ["5k – kiểm tra giới hạn trên của phán đoán cục bộ", "3,18", "L4"],
  ["5l – công cụ phân tích tĩnh", "≤ 0,12", "CPU"],
  ["5m – mô hình 27B", "15,84", "L4, giá 2,73 CU/giờ"],
  ["5n – so sánh hai phiên bản", "4,97", "L4"],
  ["5o – tự sửa rồi so sánh", "7,20", "L4 (chạy thử 2,09 + lượt đầy đủ 5,11)"],
  ["5p – đổi tên định danh", "3,35", "L4"],
], { align: [AlignmentType.LEFT, R, AlignmentType.LEFT] }));
body.push(nguon("Nguồn: docs/SO_CU.md. Chi phí trước ngày 20/11/2026 (exp1–exp4, 5a–5c) không được ghi lại."));

body.push(h1("PHỤ LỤC C. MÃ NGUỒN, DỮ LIỆU VÀ CÁCH CHẠY LẠI"));
body.push(p("Hướng dẫn đầy đủ (môi trường, dữ liệu, huấn luyện, suy luận, chấm điểm) nằm trong tệp docs/TRIEN_KHAI.md của gói mã nguồn. Bảng C.1 tóm tắt các khâu chính."));
body.push(capBang("C.1", "Mã nguồn dùng cho kết quả cuối cùng"));
body.push(tbl([2300, 4300, 2472], [
  ["Khâu", "Script (experiments/exp5_line_labels/) và preset Colab", "Nơi chạy"],
  ["Tạo nhãn theo dòng cho PrimeVul", "prepare_primevul_lines.py, clean_diff_labels.py (preset prep_pv_b80k)", "Colab"],
  ["Huấn luyện mô hình định vị dòng", "train_lines.py rồi eval_primevul.py (preset pv1: ModernBERT-base, 2048 token, tối đa 10 epoch)", "Colab GPU"],
  ["Đánh giá mô hình định vị dòng", "eval_ckpt.py; score_extra_pairs_lines.py (preset b1_modernbert_pv1); audit_d0_local.py (Hunk±2 sau NMS)", "Suy luận trên Colab GPU; chấm điểm trên máy cá nhân"],
  ["Mức hàm: tự sửa rồi so sánh", "build_e4_inputs.py → run_e4_repair.py (preset e4_pilot, e4_main) → score_e4.py", "Colab L4 (vLLM, 27B 4-bit)"],
  ["So sánh hai phiên bản (giới hạn trên)", "build_e3_inputs.py → run_e3_pairs.py (preset e3_main) → score_e3.py", "Colab L4"],
  ["Chấm điểm trên các cặp mới", "score_post148.py", "Máy cá nhân (numpy, scipy)"],
], { firstColBold: true }));
body.push(nguon("Lệnh đầy đủ, dữ liệu và các lỗi thường gặp: docs/TRIEN_KHAI.md."));
body.push(bullet("Không cần huấn luyện lại để sử dụng mô hình định vị dòng: checkpoint dùng cho mọi số liệu trong báo cáo (khoảng 300 MB) và bộ cặp tự thu thập được phát hành tại GitHub Release v1.0-nop-bai (https://github.com/phattnt/IE105/releases/tag/v1.0-nop-bai); lệnh tải: python experiments/exp5_line_labels/tai_tai_nguyen.py. Checkpoint được tải về data/colab_ckpt/slide_ModernBERT-base_2048_s0_pv1/ckpt_best.pt. Ở mức hàm không có trọng số riêng: dùng nguyên mô hình Qwen3.8-27B 4-bit."));
body.push(bullet("Mỗi thử nghiệm có tệp README.md (câu hỏi, ngưỡng đạt, kết quả, hạn chế) và PIPELINE.md (các bước, cách chạy lại) trong thư mục experiments/exp5_line_labels/thu_nghiem/<mã>/."));
body.push(bullet("Thư viện cần cài: requirements.txt (máy cá nhân) và requirements-gpu.txt (Colab) trong experiments/exp5_line_labels/. Chạy bộ kiểm thử: python -m unittest discover -s experiments/exp5_line_labels -p \"test_*.py\"."));
body.push(bullet("Định hướng và nhật ký quyết định: docs/DINH_HUONG.md; danh mục thử nghiệm: docs/THU_NGHIEM.md; định nghĩa chỉ số: docs/BO_DO.md."));

// ================================================================== tài liệu
const pageNoFooter = () => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: [PageNumber.CURRENT], size: SZ_TBL })] })] });
const pageProps = (extra = {}) => ({ page: { size: PAGE, margin: MARGIN, ...extra } });
const frame = { style: BorderStyle.DOUBLE, size: 6, color: "000000", space: 24 };

const doc = new Document({
  creator: INFO.sinhVien.map((s) => s[0]).join(", "), title: "IE105 – Phát hiện lỗ hổng C/C++ chỉ từ mã nguồn",
  styles: {
    default: { document: { run: { font: FONT, size: SZ }, paragraph: { spacing: { line: LINE } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: FONT, color: "000000" },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360, line: LINE }, outlineLevel: 0, keepNext: true } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: FONT, color: "000000" },
        paragraph: { spacing: { before: 240, after: 120, line: LINE }, outlineLevel: 1, keepNext: true } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, italics: true, font: FONT, color: "000000" },
        paragraph: { spacing: { before: 180, after: 120, line: LINE }, outlineLevel: 2, keepNext: true } },
      { id: "TieuDeDau", name: "TieuDeDau", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 28, bold: true, font: FONT },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 360, line: LINE }, keepNext: true } },
      { id: "HinhCaption", name: "HinhCaption", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: SZ_TBL, font: FONT }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 60, after: 60, line: 276 } } },
      { id: "BangCaption", name: "BangCaption", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: SZ_TBL, font: FONT }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 180, after: 80, line: 276 } } },
      { id: "GhiChu", name: "GhiChu", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 22, italics: true, font: FONT, color: "404040" }, paragraph: { alignment: AlignmentType.LEFT, spacing: { before: 60, after: 200, line: 264 } } },
    ],
  },
  numbering: { config: [
    { reference: "dau", levels: [{ level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 300 } } } }] },
    { reference: "so", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ] },
  features: { updateFields: true },
  sections: [
    { properties: pageProps({ borders: { pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE, zOrder: PageBorderZOrder.FRONT },
        pageBorderTop: frame, pageBorderBottom: frame, pageBorderLeft: frame, pageBorderRight: frame } }), children: cover },
    { properties: { type: SectionType.NEXT_PAGE, ...pageProps({ pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } }) },
      footers: { default: pageNoFooter() }, children: fm },
    { properties: { type: SectionType.NEXT_PAGE, ...pageProps({ pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } }) },
      footers: { default: pageNoFooter() }, children: body },
  ],
});
const out = path.join(HERE, "IE105_bao_cao.docx");
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(out, b); console.log("written", out, b.length); });
