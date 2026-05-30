# import gradio as gr
# from src.writing_pipeline import generate_doc
# from src.checking_pipeline import check_doc

# def write_tab():
#     """写作标签页"""
#     with gr.Tab("公文辅助写作"):
#         gr.Markdown("## 公文辅助写作")
#         instruction = gr.Textbox(
#             label="请输入写作要求",
#             placeholder="例如：请以XX大学名义，写一份关于加强实验室安全管理的通知",
#             lines=3
#         )
#         generate_btn = gr.Button("生成公文", variant="primary")
#         output = gr.Textbox(label="生成的公文", lines=15)
#         generate_btn.click(fn=generate_doc, inputs=instruction, outputs=output)

# def check_tab():
#     """检查标签页"""
#     with gr.Tab("公文规范性检查"):
#         gr.Markdown("## 公文规范性检查")
#         doc_text = gr.Textbox(
#             label="请输入待检查的公文",
#             placeholder="请粘贴需要检查的公文全文...",
#             lines=10
#         )
#         check_btn = gr.Button("开始检查", variant="primary")
#         report = gr.Textbox(label="检查报告", lines=15)
#         check_btn.click(fn=check_doc, inputs=doc_text, outputs=report)

# # 创建界面
# with gr.Blocks(title="公文辅助写作与规范性检查系统") as demo:
#     gr.Markdown("# 公文辅助写作与规范性检查系统")
#     gr.Markdown("基于大语言模型与混合增强方法的公文处理工具")
#     write_tab()
#     check_tab()

# if __name__ == "__main__":
#     demo.launch(share=False)

import gradio as gr
from src.writing_pipeline import generate_doc
from src.checking_pipeline import check_doc

DOC_TYPES = ["通知", "请示", "报告", "函", "通报", "批复", "纪要"]
EXAMPLE_INSTRUCTION = "请以XX大学名义，写一份关于加强实验室安全管理的通知"
EXAMPLE_CHECK_TEXT = "关于申请经费的报告。局领导：我们想申请一笔经费，大概5万元，请批准。另外，公车也需更换。"


def generate_with_history(instruction, history_state):
    if not instruction.strip():
        return "请输入写作要求。", history_state
    result = generate_doc(instruction)
    new_entry = {"instruction": instruction[:100], "result": result}
    history_state = [new_entry] + history_state[:4]
    return result, history_state


def check_with_progress(text):
    if not text.strip():
        return "请输入待检查的公文。"
    return check_doc(text)


# 创建 Blocks 时不再传入 theme 和 css
with gr.Blocks(title="公文辅助写作与规范性检查系统") as demo:

    gr.Markdown(
        '<div style="text-align: center; font-size: 2em; font-weight: bold; color: #1a3a5c;">'
        '📄 公文辅助写作与规范性检查系统</div>'
        '<div style="text-align: center; font-size: 1em; color: #666; margin-bottom: 1.5em;">'
        '基于大语言模型与混合增强方法 · RAG检索 · 规则引擎</div>'
    )

    with gr.Tabs():
        # ==================== 标签页1：公文写作 ====================
        with gr.TabItem("✏️ 公文辅助写作"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 写作参数设置")
                    doc_type = gr.Dropdown(
                        choices=DOC_TYPES,
                        label="文种选择",
                        value="通知",
                        interactive=True
                    )

                    gr.Markdown("### 写作指令")
                    instruction = gr.Textbox(
                        label="请描述写作要求",
                        placeholder="例如：请以XX大学名义，写一份关于加强实验室安全管理的通知",
                        lines=4
                    )

                    with gr.Row():
                        submit_btn = gr.Button("🚀 生成公文", variant="primary", size="lg")
                        example_btn = gr.Button("📋 填充示例", size="lg")

                    example_btn.click(
                        fn=lambda: EXAMPLE_INSTRUCTION,
                        outputs=instruction
                    )

                    gr.Markdown("### 生成历史")
                    history = gr.JSON(
                        label="最近生成记录",
                        value=[]
                    )

                with gr.Column(scale=2):
                    gr.Markdown("### 生成的公文")
                    output = gr.Textbox(
                        label="",
                        lines=20,
                        placeholder="点击「生成公文」按钮后，此处将显示生成的公文……"
                    )

            submit_btn.click(
                fn=generate_with_history,
                inputs=[instruction, history],
                outputs=[output, history]
            )

        # ==================== 标签页2：公文规范性检查 ====================
        with gr.TabItem("🔍 规范性检查"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 待检公文")
                    check_text = gr.Textbox(
                        label="请粘贴需要检查的公文全文",
                        placeholder="例如：关于申请经费的报告。局领导：我们想申请一笔经费，大概5万元，请批准。",
                        lines=15
                    )

                    with gr.Row():
                        check_btn = gr.Button("🔍 开始检查", variant="primary", size="lg")
                        check_example_btn = gr.Button("📋 填充示例", size="lg")

                    check_example_btn.click(
                        fn=lambda: EXAMPLE_CHECK_TEXT,
                        outputs=check_text
                    )

                with gr.Column(scale=2):
                    gr.Markdown("### 检查报告")
                    check_report = gr.Textbox(
                        label="",
                        lines=20,
                        placeholder="点击「开始检查」按钮后，此处将显示结构化检查报告……"
                    )

            check_btn.click(
                fn=check_with_progress,
                inputs=check_text,
                outputs=check_report
            )

        # ==================== 标签页3：使用说明 ====================
        with gr.TabItem("📖 使用说明"):
            gr.Markdown("""
            ### 📄 公文辅助写作与规范性检查系统

            **系统简介**

            本系统基于大语言模型（DeepSeek-V4）与混合增强方法，提供公文辅助写作和规范性检查两大功能。
            系统不进行任何模型微调，而是通过检索增强生成（RAG）和规则引擎来提升公文处理的质量。

            **功能一：公文辅助写作**

            1. 在左侧选择文种（通知、请示、报告等）。
            2. 在写作指令框中用自然语言描述您的写作需求。
            3. 点击「生成公文」按钮，系统将自动检索相关法规和范文，生成规范的公文初稿。
            4. 生成结果可直接复制使用。

            **功能二：规范性检查**

            1. 将待检公文全文粘贴到左侧文本框中。
            2. 点击「开始检查」按钮，系统将自动进行格式检查和语义诊断。
            3. 检查报告包含：错误类型、严重等级、原文定位、法规依据和修改建议。

            **检查覆盖的错误类型**

            - 形式规范：文种误用、标题要素残缺、主送机关不当、发文字号格式错误、成文日期格式错误
            - 内容规范：一文多事、报告夹带请示事项、越级行文、用语口语化、特定表述失当

            **技术特点**

            - 无需微调：基于大模型API调用，零训练成本
            - 知识可更新：法规和范文存储于向量数据库，可随时扩充
            - 结果可解释：检查报告引用具体法规条款，可溯源

            **注意事项**

            - 本系统为学术研究原型，生成的公文仅供参考，正式发文请以单位审核为准。
            - 系统采用RAG检索增强技术，知识库包含《党政机关公文处理工作条例》及相关范文。
            """)

    gr.Markdown(
        '<div style="text-align: center; color: #999; font-size: 0.85em; margin-top: 2em;">'
        '基于大语言模型的公文辅助写作与规范性检查方法研究 · 毕业设计原型系统<br>'
        '技术路线：DeepSeek-V4-Flash + RAG检索增强 + 规则引擎 '
        '</div>'
    )


if __name__ == "__main__":
    # 将所有界面美化参数移到 launch() 中
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        theme=gr.themes.Soft(),
        css="""
        .main-title { text-align: center; font-size: 2em; font-weight: bold; margin-bottom: 0.5em; color: #1a3a5c; }
        .sub-title { text-align: center; font-size: 1em; color: #666; margin-bottom: 1.5em; }
        .footer { text-align: center; color: #999; font-size: 0.85em; margin-top: 2em; }
        """
    )