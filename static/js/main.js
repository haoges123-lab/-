// 跳转到页面
function goTo(page) {
    window.location.href = `/${page}`;
}

// 获取当前用户信息
async function getCurrentUser() {
    try {
        const resp = await fetch('/api/current-user', { credentials: 'include' });
        const data = await resp.json();
        if (!data.logged_in) {
            window.location.href = '/login';
            return null;
        }
        return data.user;
    } catch (e) {
        window.location.href = '/login';
        return null;
    }
}

// 通用API请求
async function apiRequest(url, method = 'GET', body = null) {
    const options = {
        method,
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include'
    };
    if (body) {
        options.body = JSON.stringify(body);
    }
    const resp = await fetch(url, options);
    return resp.json();
}

// 显示加载遮罩
function showLoading(text = '处理中...') {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        const textEl = overlay.querySelector('.loading-text');
        if (textEl) textEl.textContent = text;
        overlay.classList.add('active');
    }
}

// 隐藏加载遮罩
function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.remove('active');
    }
}

// 显示提示消息
function showMessage(msg, type = 'error') {
    const existing = document.querySelector('.message-box');
    if (existing) existing.remove();

    const box = document.createElement('div');
    box.className = `message-box ${type}`;
    box.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        padding: 15px 30px;
        border-radius: 10px;
        z-index: 2000;
        background: ${type === 'error' ? '#e74c3c' : '#27ae60'};
        color: white;
        font-weight: 500;
    `;
    box.textContent = msg;
    document.body.appendChild(box);

    setTimeout(() => box.remove(), 3000);
}

// ==================== 登录页面 ====================
async function handleLogin(e) {
    e.preventDefault();
    const form = e.target;
    const msgEl = document.getElementById('message');

    const data = {
        name: form.name.value,
        password: form.password.value
    };

    if (!data.name || !data.password) {
        msgEl.textContent = '请填写所有字段';
        msgEl.className = 'error';
        return;
    }

    showLoading('登录中...');

    try {
        const result = await apiRequest('/api/login', 'POST', data);
        hideLoading();

        if (result.success) {
            window.location.href = '/upload';
        } else {
            msgEl.textContent = result.message;
            msgEl.className = 'error';
        }
    } catch (e) {
        hideLoading();
        msgEl.textContent = '网络错误';
        msgEl.className = 'error';
    }
}

// ==================== 注册页面 ====================
async function handleRegister(e) {
    e.preventDefault();
    const form = e.target;
    const msgEl = document.getElementById('message');

    const password = form.password.value;
    const confirmPassword = form.confirm_password.value;

    if (password !== confirmPassword) {
        msgEl.textContent = '两次密码输入不一致';
        msgEl.className = 'error';
        return;
    }

    const data = {
        name: form.name.value,
        gender: form.gender.value,
        age: parseInt(form.age.value),
        password: password
    };

    if (!data.name || !data.gender || !data.age || !data.password) {
        msgEl.textContent = '请填写所有字段';
        msgEl.className = 'error';
        return;
    }

    showLoading('注册中...');

    try {
        const result = await apiRequest('/api/register', 'POST', data);
        hideLoading();

        if (result.success) {
            alert('注册成功，请登录');
            window.location.href = '/login';
        } else {
            msgEl.textContent = result.message;
            msgEl.className = 'error';
        }
    } catch (e) {
        hideLoading();
        msgEl.textContent = '网络错误';
        msgEl.className = 'error';
    }
}

// ==================== 登出 ====================
async function handleLogout() {
    try {
        await apiRequest('/api/logout');
        window.location.href = '/login';
    } catch (e) {
        window.location.href = '/login';
    }
}
