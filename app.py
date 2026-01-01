import streamlit as st
import os
from PIL import Image

# ================= 配置页面 =================
st.set_page_config(
    page_title="美团外卖差评申诉工具",
    page_icon="🍣",
    layout="wide"
)

# ================= 数据加载 =================
APPEAL_DATABASE = {
    "分量少": {
        "options": {
            "1.用户提出额外要求导致差评→用户提出不合理要求": {
                "action": "截图订单备注保存图片。",
                "content": "商家正常出餐，用户提出不合理要求，商家无法满足非商家原因，申请屏蔽。"
            },
            "2.用户提出额外要求导致差评→用户未备注产生差评": {
                "action": "用自己手机在点餐平台找到对应商品，截图商品描述（没有描述可以自己添加，截完图记得删除/恢复原来描述）。",
                "content": "餐品分量都有在前端描述，且商家正常出餐，用户未备注需求，申请屏蔽这条评价。"
            }
        }
    },
    "出餐慢导致配送慢/配送超时/有存在超时的差评": {
        "options": {
            "1.骑手原因导致差评→骑手配送超时": {
                "action": "截图含有骑手配送超时订单截图/评价中显示超时时间图片。",
                "content": "骑手配送超时导致用户不满，却给商家差评，非商家原因申请屏蔽。"
            },
            "2.骑手原因导致差评→骑手服务问题": {
                "action": "截图顾客骑手对话/顾客评价对骑手不满内容截图。",
                "content": "骑手配送服务态度不好，导致用户不满却给商家差评，非商家原因申请屏蔽。"
            }
        }
    },
    "不好吃/餐品未达预期/没有多给酱料/口味不符": {
        "options": {
            "1.用户提出额外要求导致差评→用户未备注产生差评": {
                "action": "截图用户订单未备注图片。",
                "content": "商家正常出餐，用户未备注具体口味等需求，用户个人口味问题非商家原因申请屏蔽。"
            },
            "2.用户提出额外要求导致差评→用户提出不合理要求": {
                "action": "截图不合理要求文字图片。",
                "content": "商家正常出餐，用户提出额外不合理要求，商家小本生意无法满足，非商家原因申请屏蔽。"
            }
        }
    },
    "同行差评/不知/无法选择类型的": {
        "options": {
            "同行或特殊身份给差评 (情况1: 无法联系/恶意)": {
                "action": "无需特殊动作（但建议准备通话记录截图）。",
                "content": "打了多次电话都打不通!发消息也不回、昨天一个也是、打电话接通了，他说他没有点单、同行恶意差评!申请屏蔽此评价，希望平台能公正处理。"
            },
            "同行或特殊身份给差评 (情况2: 确认为同行)": {
                "action": "无需特殊动作（但建议准备骑手沟通截图）。",
                "content": "骑手告诉我这一单是附近同行点的，叫他不要送到店里，送到旁边去，是同行恶意给的差评。"
            }
        }
    }
}

# 确保图片存储目录存在
UPLOAD_DIR = "uploaded_cases"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# ================= 顶部标题 =================
st.title("🍣 寿司鲜生 | 差评申诉助手")

# ================= 标签页导航 =================
tab1, tab2, tab3 = st.tabs(["📝 申诉操作指引", "🖼️ 案例图片库", "📤 上传图片案例"])

# ================= 标签页 1：申诉指引 =================
with tab1:
    # --- 搜索框 ---
    search_term = st.text_input("🔍 搜索关键词 (如: 骑手, 备注, 同行)", "")

    # 如果有搜索内容，优先显示搜索结果
    if search_term:
        st.subheader(f"关于 '{search_term}' 的搜索结果：")
        found = False
        for cat, content in APPEAL_DATABASE.items():
            for sub_cat, details in content["options"].items():
                full_text = f"{cat} {sub_cat} {details['action']} {details['content']}"
                if search_term in full_text:
                    found = True
                    with st.expander(f"{cat} - {sub_cat}"):
                        st.markdown(f"**所需动作：**\n{details['action']}")
                        st.markdown("**申诉内容：**")
                        st.code(details['content'], language='text')
        if not found:
            st.warning("未找到相关内容。")

    else:
        # === ✨ 修改点1：绿色背景标题 ✨ ===
        st.markdown("""
            <style>
            .green-header {
                background-color: #e6fffa;
                color: #006400;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                margin-bottom: 5px;
                border: 1px solid #b3f0e0;
            }
            </style>
            <div class="green-header">
                ✅ 请根据评价内容选择差评类型
            </div>
            """, unsafe_allow_html=True)

        # 1. 选择分类 (隐藏了原本丑陋的 label，因为上面有绿色的了)
        category_list = list(APPEAL_DATABASE.keys())
        selected_category = st.selectbox("请选择差评分类", category_list, label_visibility="collapsed")

        st.divider()

        # === ✨ 修改点2：取消按钮，直接展示该分类下所有情况 ✨ ===
        if selected_category:
            options_dict = APPEAL_DATABASE[selected_category]["options"]

            # 遍历该分类下的所有情况
            for scenario_name, details in options_dict.items():
                # 使用 container 把每一条情况包起来，显得整洁
                with st.container():
                    st.subheader(f"📌 {scenario_name}")  # 标题

                    c1, c2 = st.columns([1, 1.5])  # 左边窄一点，右边宽一点

                    with c1:
                        st.write("**👉 所需动作：**")
                        st.info(details['action'])

                    with c2:
                        st.write("**💬 申诉内容：**")
                        st.code(details['content'], language="text")

                    st.markdown("---")  # 每一条情况中间加个分割线

            # 4. 关联展示该分类下的图片案例 (放在最后)
            st.write("🖼️ **相关参考案例**")
            images = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('png', 'jpg', 'jpeg'))]
            related_images = [img for img in images if selected_category.split('/')[0] in img]
            display_images = related_images if related_images else images

            if display_images:
                img_cols = st.columns(4)
                for idx, img_file in enumerate(display_images):
                    with img_cols[idx % 4]:
                        image = Image.open(os.path.join(UPLOAD_DIR, img_file))
                        st.image(image, caption=img_file, use_container_width=True)
            else:
                st.caption("暂无相关图片。")

# ================= 标签页 2：案例图片库 =================
with tab2:
    st.header("全量案例库")
    images = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('png', 'jpg', 'jpeg'))]
    if images:
        cols = st.columns(3)
        for idx, img_file in enumerate(images):
            with cols[idx % 3]:
                image = Image.open(os.path.join(UPLOAD_DIR, img_file))
                st.image(image, caption=img_file, use_container_width=True)
    else:
        st.info("目前还没有上传任何案例图片。")

# ================= 标签页 3：上传案例 =================
with tab3:
    st.header("上传新案例")
    st.write("请上传申诉成功的截图，供其他店长学习。")

    uploaded_file = st.file_uploader("选择图片...", type=['jpg', 'png', 'jpeg'])
    img_name = st.text_input("图片命名 (建议包含: 分类_店名)", placeholder="例如: 分量少_福田店案例")

    if st.button("保存图片"):
        if uploaded_file is not None and img_name:
            file_ext = uploaded_file.name.split('.')[-1]
            save_path = os.path.join(UPLOAD_DIR, f"{img_name}.{file_ext}")
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.success(f"✅ 成功上传: {img_name}.{file_ext}")
        else:
            st.error("请选择图片并输入名称。")