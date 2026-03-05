<template>
  <div class="chat-container">
    <!-- 聊天框头部 -->
    <div class="chat-header">
      <h3>文档问答助手</h3>
    </div>

    <!-- 可滚动聊天区域 -->
    <div class="chat-messages" ref="chatMessages">
      <!-- 系统欢迎消息 -->
      <div class="message bot-message">
        <div class="avatar">🤖</div>
        <div class="content">
          你好！请上传文档后提问，我会基于文档内容回答你的问题～
        </div>
      </div>

      <!-- 聊天消息列表 -->
      <div
        v-for="(msg, index) in messageList"
        :key="index"
        :class="['message', msg.role === 'user' ? 'user-message' : 'bot-message']"
      >
        <div class="avatar">{{ msg.role === 'user' ? '👤' : '🤖' }}</div>
        <div class="content">{{ msg.content }}</div>
      </div>

      <!-- 加载中提示 -->
      <div v-if="loading" class="message bot-message">
        <div class="avatar">🤖</div>
        <div class="content loading">思考中...</div>
      </div>
    </div>

    <!-- 文档上传区域 -->
    <div class="upload-area">
      <input
        type="file"
        ref="fileInput"
        @change="handleFileUpload"
        accept=".pdf,.txt,.docx"
        class="file-input"
      />
      <button @click="$refs.fileInput.click()" class="upload-btn">
        📁 上传文档
      </button>
      <span v-if="uploadedFileName">{{ uploadedFileName }}</span>
    </div>

    <!-- 输入框区域 -->
    <div class="chat-input">
      <textarea
        v-model="inputMessage"
        placeholder="请输入你的问题（基于上传的文档）..."
        @keyup.enter="sendMessage"
        class="input-area"
      ></textarea>
      <button
        @click="sendMessage"
        class="send-btn"
        :disabled="!inputMessage.trim() || !uploadedFileName || loading"
      >
        发送
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue';
import { sendChatMessage, uploadDocument } from '../api/index.js';

// 聊天消息列表
const messageList = ref([]);
// 输入框内容
const inputMessage = ref('');
// 加载状态
const loading = ref(false);
// 聊天容器DOM（用于滚动）
const chatMessages = ref(null);
// 已上传的文件名
const uploadedFileName = ref('');
// 已上传的文件ID（本地简化：用文件名代替）
const fileId = ref('');

// 监听消息列表变化，自动滚动到底部
watch(messageList, () => {
  if (chatMessages.value) {
    chatMessages.value.scrollTop = chatMessages.value.scrollHeight;
  }
}, { deep: true });

// 初始化滚动
onMounted(() => {
  if (chatMessages.value) {
    chatMessages.value.scrollTop = chatMessages.value.scrollHeight;
  }
});

// 处理文档上传
const handleFileUpload = async (e) => {
  const file = e.target.files[0];
  if (!file) return;

  // 构造FormData
  const formData = new FormData();
  formData.append('document', file);

   try {
    const res = await uploadDocument(formData);
    // 原代码：console.log("上传接口返回完整数据：", res);
    // 替换为：直接打印 res.data（展开的后端返回数据）
    console.log("后端返回的核心数据：", res.data);
    // 也可以打印 res.data 的具体字段，精准定位
    console.log("file_id是否存在：", res.data.data.file_id);
    console.log("返回的msg：", res.data.msg);

    uploadedFileName.value = file.name;
    fileId.value = res.data.data.file_id;
    alert('文档上传成功！现在可以提问了～');
  } catch (err) {
    console.error("上传接口报错：", err);
    alert('文档上传失败：' + err.message);
  }

  e.target.value = '';
};

// 发送消息
const sendMessage = async () => {
  const message = inputMessage.value.trim();

 // ===== 新增调试打印（关键！）=====
  console.log("准备发送的问题：", message);
  console.log("当前的fileId：", fileId.value);
  console.log("loading状态：", loading.value);
  // ================================

  if (!message || !fileId.value || loading.value) return;


  // 1. 添加用户消息到聊天框
  messageList.value.push({ role: 'user', content: message });
  // 2. 清空输入框
  inputMessage.value = '';
  // 3. 开启加载状态
  loading.value = true;
  try {
    // 4. 调用后端聊天接口（传问题+文件ID）
    const res = await sendChatMessage({
      question: message,
      file_id: fileId.value
    });
    // 5. 添加机器人回复到聊天框
   messageList.value.push({ role: 'bot', content: res.data.data.answer });
  } catch (err) {
    messageList.value.push({
      role: 'bot',
      content: '抱歉，回答失败：' + (err.message || '服务器错误')
    });
  } finally {
    // 6. 关闭加载状态
    loading.value = false;
  }

};
</script>

<style scoped>
/* 全局容器：让整个聊天框在页面中垂直+水平居中 */
.chat-container {
  width: 90%;
  max-width: 800px;
  height: 90vh;
  max-height: 800px;
  /* 移除原来的 margin */
  /* margin: 20px auto; */
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  background: #fff;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  /* 新增：绝对定位 + 居中技巧 */
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

/* 聊天头部 */
.chat-header {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  text-align: center;
  background: #fafafa;
}

.chat-header h3 {
  margin: 0;
  color: #333;
  font-size: 18px;
  font-weight: 500;
}

/* 聊天消息区域 */
.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #fafafa;
  scroll-behavior: smooth;
}

/* 消息通用样式 */
.message {
  display: flex;
  margin-bottom: 16px;
  max-width: 80%;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 用户消息（右侧） */
.user-message {
  flex-direction: row-reverse;
  margin-left: auto;
}

/* 机器人消息（左侧） */
.bot-message {
  flex-direction: row;
  margin-right: auto;
}

/* 头像 */
.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #e5e7eb;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.user-message .avatar {
  background: #3b82f6;
  color: white;
  margin-left: 12px;
}

.bot-message .avatar {
  background: #f3f4f6;
  margin-right: 12px;
}

/* 消息内容 */
.content {
  padding: 12px 16px;
  border-radius: 18px;
  line-height: 1.6;
  font-size: 14px;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.user-message .content {
  background: #3b82f6;
  color: white;
  border-bottom-right-radius: 4px;
}

.bot-message .content {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
  color: #333;
}

/* 加载中样式 */
.loading {
  color: #9ca3af;
  animation: blink 1.5s infinite;
}

@keyframes blink {
  0% { opacity: 0.5; }
  50% { opacity: 1; }
  100% { opacity: 0.5; }
}

/* 上传区域 */
.upload-area {
  padding: 12px 20px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fff;
}

.file-input {
  display: none;
}

.upload-btn {
  padding: 8px 16px;
  border: 1px solid #3b82f6;
  border-radius: 8px;
  background: #fff;
  color: #3b82f6;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

.upload-btn:hover {
  background: #f0f7ff;
  border-color: #2563eb;
}

.upload-area span {
  color: #666;
  font-size: 13px;
}

/* 输入框区域 */
.chat-input {
  padding: 16px 20px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  gap: 12px;
  background: #fff;
  border-radius: 0 0 16px 16px;
}

.input-area {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  resize: none;
  height: 56px;
  font-size: 14px;
  line-height: 1.5;
  outline: none;
  transition: border-color 0.2s ease;
}

.input-area:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.send-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 12px;
  background: #3b82f6;
  color: white;
  cursor: pointer;
  font-size: 14px;
  white-space: nowrap;
  transition: all 0.2s ease;
}

.send-btn:disabled {
  background: #93c5fd;
  cursor: not-allowed;
}

.send-btn:hover:not(:disabled) {
  background: #2563eb;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2);
}
</style>