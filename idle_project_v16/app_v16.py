import streamlit as st
import json
import os

st.set_page_config(
    page_title="校园闲置交易平台V16",
    page_icon="🛒",
    layout="wide"
)

USERS_FILE = "users.json"
ITEMS_FILE = "items.json"

# 初始化文件
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump({"admin": "admin123"}, f, ensure_ascii=False)

if not os.path.exists(ITEMS_FILE):
    with open(ITEMS_FILE, "w", encoding="utf-8") as f:
        json.dump([], f, ensure_ascii=False)

# 读取用户
def load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# 保存用户
def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False)

# 读取商品
def load_items():
    with open(ITEMS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# 保存商品
def save_items(items):
    with open(ITEMS_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False)

# session
if "login" not in st.session_state:
    st.session_state.login = False

if "user" not in st.session_state:
    st.session_state.user = ""

# 登录注册页面
if not st.session_state.login:

    st.title("🏫 校园闲置交易平台 V16")

    tab1, tab2 = st.tabs(["登录", "注册"])

    with tab1:
        username = st.text_input("用户名")
        password = st.text_input("密码", type="password")

        if st.button("登录"):
            users = load_users()

            if username in users and users[username] == password:
                st.session_state.login = True
                st.session_state.user = username
                st.rerun()
            else:
                st.error("用户名或密码错误")

    with tab2:
        new_user = st.text_input("新用户名")
        new_pass = st.text_input("新密码", type="password")

        if st.button("注册"):
            users = load_users()

            if new_user in users:
                st.error("用户名已存在")
            elif new_user == "":
                st.error("用户名不能为空")
            else:
                users[new_user] = new_pass
                save_users(users)
                st.success("注册成功")

else:

    is_admin = st.session_state.user == "admin"

    st.sidebar.success(
        f"当前用户：{st.session_state.user}"
    )

    if is_admin:
        menu = st.sidebar.selectbox(
            "功能",
            ["商品市场", "发布商品", "管理员后台"]
        )
    else:
        menu = st.sidebar.selectbox(
            "功能",
            ["商品市场", "发布商品"]
        )

    if st.sidebar.button("退出登录"):
        st.session_state.login = False
        st.session_state.user = ""
        st.rerun()

    # 发布商品
    if menu == "发布商品":

        st.header("发布商品")

        name = st.text_input("商品名称")

        price = st.number_input(
            "价格",
            min_value=0.0
        )

        desc = st.text_area("商品描述")

        contact = st.text_input("联系方式")

        image = st.file_uploader(
            "上传图片",
            type=["jpg", "png", "jpeg"]
        )

        if st.button("发布商品"):

            items = load_items()

            image_path = ""

            if image:

                if not os.path.exists("uploads"):
                    os.mkdir("uploads")

                image_path = os.path.join(
                    "uploads",
                    image.name
                )

                with open(image_path, "wb") as f:
                    f.write(image.getbuffer())

            items.append({
                "name": name,
                "price": price,
                "desc": desc,
                "seller": st.session_state.user,
                "contact": contact,
                "image": image_path
            })

            save_items(items)

            st.success("发布成功")
    # 商品市场
    elif menu == "商品市场":

        st.header("商品市场")

        items = load_items()

        if len(items) == 0:
            st.info("暂无商品")

        for i, item in enumerate(items):

            st.subheader(item.get("name", "未命名商品"))

            st.write("💰价格：￥", item.get("price", 0))

            st.write(
                "📝描述：",
                item.get("desc", "暂无描述")
            )

            st.write(
                "👤卖家：",
                item.get("seller", "未知用户")
            )

            if item.get("image", "") != "":
                try:
                    st.image(
                        item["image"],
                        width=250
                    )
                except:
                    st.warning("图片加载失败")

            if st.button(
                f"联系卖家{i}"
            ):
                st.info(
                    f"联系方式：{item.get('contact', '未填写')}"
                )

            if (
                item.get("seller", "")
                == st.session_state.user
            ):

                if st.button(f"删除商品{i}"):

                    items.pop(i)

                    save_items(items)

                    st.rerun()

            st.divider()

    # 管理员后台
    elif menu == "管理员后台":

        st.header("管理员后台")

        st.subheader("全部用户")

        users = load_users()

        for username in users:

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(username)

            with col2:

                if (
                    username != "admin"
                    and st.button(
                        f"删除用户_{username}"
                    )
                ):

                    users.pop(username)

                    save_users(users)

                    st.success("删除成功")

                    st.rerun()

        st.divider()

        st.subheader("全部商品")

        items = load_items()

        for i, item in enumerate(items):

            st.write(
                f"{item.get('name','未命名商品')} "
                f"（卖家：{item.get('seller','未知')}）"
            )

            if st.button(
                f"管理员删除商品{i}"
            ):

                items.pop(i)

                save_items(items)

                st.success("删除成功")

                st.rerun()
