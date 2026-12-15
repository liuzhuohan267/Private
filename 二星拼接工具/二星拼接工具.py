# -*- coding: utf-8 -*-
"""
二星拼接工具
支持：2星拼接4星、2星拼接5星；各位置独立输入；保留/删除；空格分隔结果；
复制到剪贴板；TXT 导出。
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

PAIR_MAP = {
    4: [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    5: [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2),
        (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)],
}
POSITION_NAMES = {
    4: ["千百位", "千十位", "千个位", "百十位", "百个位", "十个位"],
    5: ["万千位", "万百位", "万十位", "万个位", "千百位",
        "千十位", "千个位", "百十位", "百个位", "十个位"],
}

class PairJoinerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("二星拼接工具")
        self.root.geometry("1050x760")
        self.root.minsize(820, 620)
        self.root.configure(bg="#f2f4f7")
        self.digits = 4
        self.entries = []
        self.results = []
        self._build_ui()
        self._build_fields()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 15, "bold"))
        style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=7)
        style.configure("TLabel", font=("Microsoft YaHei UI", 10))
        style.configure("TLabelframe.Label", font=("Microsoft YaHei UI", 10, "bold"))

        header = ttk.Frame(self.root, padding=(14, 12))
        header.pack(fill="x")
        ttk.Label(header, text="二星拼接工具", style="Title.TLabel").pack(side="left")
        self.mode_var = tk.IntVar(value=4)
        ttk.Radiobutton(header, text="2星拼接4星", variable=self.mode_var,
                        value=4, command=self._change_mode).pack(side="left", padx=(30, 8))
        ttk.Radiobutton(header, text="2星拼接5星", variable=self.mode_var,
                        value=5, command=self._change_mode).pack(side="left", padx=8)

        controls = ttk.LabelFrame(self.root, text="拼接设置", padding=12)
        controls.pack(fill="x", padx=14, pady=(0, 10))
        self.filter_var = tk.StringVar(value="keep")
        ttk.Label(controls, text="筛选模式：").pack(side="left")
        ttk.Radiobutton(controls, text="保留（满足所有已填写位置）",
                        variable=self.filter_var, value="keep").pack(side="left", padx=5)
        ttk.Radiobutton(controls, text="删除（排除命中任一已填写位置）",
                        variable=self.filter_var, value="remove").pack(side="left", padx=12)
        ttk.Label(controls, text="每个输入框填写两位数字组合，可用空格、逗号或换行分隔；留空表示不限制。",
                  foreground="#555").pack(side="left", padx=15)

        self.fields_frame = ttk.LabelFrame(self.root, text="各位置独立输入", padding=10)
        self.fields_frame.pack(fill="x", padx=14, pady=(0, 10))

        action = ttk.Frame(self.root, padding=(14, 0, 14, 10))
        action.pack(fill="x")
        ttk.Button(action, text="开始拼接", command=self.generate).pack(side="left")
        ttk.Button(action, text="复制全部号码", command=self.copy_results).pack(side="left", padx=8)
        ttk.Button(action, text="导出 TXT", command=self.export_txt).pack(side="left")
        ttk.Button(action, text="清空条件", command=self.clear_fields).pack(side="left", padx=8)
        self.count_var = tk.StringVar(value="结果注数：0")
        ttk.Label(action, textvariable=self.count_var,
                  font=("Microsoft YaHei UI", 11, "bold")).pack(side="right")

        result_frame = ttk.LabelFrame(self.root, text="号码结果（每个号码以空格隔开）", padding=10)
        result_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.result_text = tk.Text(result_frame, wrap="word", font=("Consolas", 11),
                                   height=18, undo=False)
        scroll = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scroll.set)
        self.result_text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.status_var = tk.StringVar(value="就绪。输入各位置的二位组合后点击“开始拼接”。")
        ttk.Label(self.root, textvariable=self.status_var, anchor="w",
                  padding=(14, 5), foreground="#555").pack(fill="x")

    def _build_fields(self):
        for widget in self.fields_frame.winfo_children():
            widget.destroy()
        self.entries.clear()
        names = POSITION_NAMES[self.digits]
        columns = 5
        for i, name in enumerate(names):
            box = ttk.Frame(self.fields_frame, padding=5)
            box.grid(row=i // columns, column=i % columns, sticky="nsew")
            ttk.Label(box, text=f"{i+1}. {name}").pack(anchor="w", pady=(0, 4))
            entry = tk.Text(box, width=17, height=5, font=("Consolas", 10), wrap="none")
            entry.pack(fill="both", expand=True)
            entry.insert("1.0", "")
            ttk.Button(box, text="清空", command=lambda e=entry: e.delete("1.0", "end")).pack(anchor="e", pady=(3, 0))
            self.entries.append(entry)
        for col in range(columns):
            self.fields_frame.columnconfigure(col, weight=1)

    def _change_mode(self):
        self.digits = self.mode_var.get()
        self.results = []
        self._build_fields()
        self.result_text.delete("1.0", "end")
        self.count_var.set("结果注数：0")
        self.status_var.set(f"已切换到 2星拼接{self.digits}星。")

    def _parse_inputs(self):
        parsed = []
        for i, entry in enumerate(self.entries):
            raw = entry.get("1.0", "end").strip()
            tokens = [x for x in raw.replace("，", " ").replace(",", " ")
                      .replace("；", " ").replace(";", " ").split()]
            values = set()
            for token in tokens:
                if len(token) != 2 or not token.isdigit():
                    raise ValueError(f"{POSITION_NAMES[self.digits][i]}： “{token}”不是有效的两位数字。示例：05、12、89。")
                values.add(token)
            parsed.append(values)
        return parsed

    def generate(self):
        try:
            sets = self._parse_inputs()
        except ValueError as exc:
            messagebox.showerror("输入有误", str(exc))
            return
        mode = self.filter_var.get()
        pairs = PAIR_MAP[self.digits]
        results = []
        for number in range(10 ** self.digits):
            candidate = str(number).zfill(self.digits)
            hits = []
            for idx, (a, b) in enumerate(pairs):
                allowed = sets[idx]
                hits.append(not allowed or candidate[a] + candidate[b] in allowed)
            if mode == "keep":
                accepted = all(hits)
            else:
                # 删除模式：任意一个已填写位置命中，就排除该号码。
                accepted = not any(
                    bool(sets[idx]) and candidate[a] + candidate[b] in sets[idx]
                    for idx, (a, b) in enumerate(pairs)
                )
            if accepted:
                results.append(candidate)

        self.results = results
        self.result_text.delete("1.0", "end")
        # Display in whitespace-separated groups; line wraps naturally in the text area.
        self.result_text.insert("1.0", " ".join(results))
        self.count_var.set(f"结果注数：{len(results):,}")
        self.status_var.set(f"拼接完成：共生成 {len(results):,} 个号码。")
        if not results:
            self.status_var.set("没有符合条件的号码，请检查输入条件或切换模式。")

    def copy_results(self):
        if not self.results:
            messagebox.showinfo("提示", "请先生成号码，再复制。")
            return
        text = " ".join(self.results)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        self.status_var.set(f"已复制全部 {len(self.results):,} 个号码。")

    def export_txt(self):
        if not self.results:
            messagebox.showinfo("提示", "请先生成号码，再导出。")
            return
        path = filedialog.asksaveasfilename(
            title="导出号码", defaultextension=".txt",
            filetypes=[("文本文件", "*.txt")],
            initialfile=f"二星拼接{self.digits}星结果.txt")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig") as f:
                f.write(" ".join(self.results))
            self.status_var.set(f"已导出：{path}")
        except OSError as exc:
            messagebox.showerror("导出失败", str(exc))

    def clear_fields(self):
        for entry in self.entries:
            entry.delete("1.0", "end")
        self.results = []
        self.result_text.delete("1.0", "end")
        self.count_var.set("结果注数：0")
        self.status_var.set("输入条件和结果已清空。")

if __name__ == "__main__":
    root = tk.Tk()
    app = PairJoinerApp(root)
    root.mainloop()
