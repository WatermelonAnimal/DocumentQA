<template>
  <div class="page-wrapper">
    <div class="file-manager-container">
      <div class="file-manager-header">
        <div class="header-left">
          <button class="back-btn" @click="handleBack">
            ← 返回
          </button>
          <h2>文档管理中心</h2>
        </div>
        <div class="upload-area">
          <label class="upload-btn">
            <input
              type="file"
              ref="fileInput"
              multiple
              accept=".pdf,.txt,.docx"
              @change="handleFileUpload"
              hidden
            />
            <button type="button" class="btn primary-btn" @click="$refs.fileInput.click()">
              上传文档
            </button>
          </label>
          <span class="tip-text">支持批量上传 PDF/TXT/DOCX 格式文件</span>
        </div>
      </div>

      <div class="file-list-section">
        <div v-if="fileList.length === 0 && !loading" class="empty-state">
          <div class="empty-icon">📂</div>
          <p>暂无上传的文档，点击「上传文档」开始添加</p>
        </div>

        <div v-if="loading" class="loading-state">
          <div class="loading-spinner"></div>
          <p>正在加载文档列表...</p>
        </div>

        <div v-else class="file-list">
          <div class="file-list-header">
            <span class="col-name">文件名</span>
            <span class="col-operation">操作</span>
          </div>
          <div class="file-item" v-for="(file, index) in fileList" :key="index">
            <span class="file-name">{{ file }}</span>
            <button
              class="btn danger-btn"
              @click="handleDeleteFile(file)"
            >
              删除
            </button>
          </div>
          <div class="file-count">共 {{ fileCount }} 个文档</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import {deleteDocument, getMessage, uploadDocument} from "@/api/index.js";
import {useRouter} from "vue-router";

// 响应式数据
const fileList = ref([]); // 文件列表
const fileCount = ref(0); // 文件数量
const loading = ref(false); // 加载状态
const router = useRouter()

const handleBack = () => {
  router.back();
};

// 初始化：获取文件列表
onMounted(() => {
  getFileList();
});

// 1. 获取media目录下的文件列表
const getFileList = async () => {
  try {
    loading.value = true;
    const res = await getMessage(); // 替换为你的后端接口地址
    if (res.data.code === 200) {
      fileList.value = res.data.files_name_list;
      fileCount.value = res.data.name_list_count;
    } else {
      alert(`获取文件列表失败：${res.data.msg}`);
    }
  } catch (err) {
    console.error('获取文件列表报错：', err);
    alert(`获取文件列表失败：${err.response?.data?.msg || err.message}`);
  } finally {
    loading.value = false;
  }
};

// 2. 批量上传文件
const handleFileUpload = async (e) => {
   //获取文件并判断
  const files = e.target.files;
  if (!files || files.length === 0) return;

  // 构造FormData
  const formData = new FormData();
  for(let i = 0;i<files.length;i++)
    formData.append('documents', files[i]);

   try {
    const res = await uploadDocument(formData);
    // 原代码：console.log("上传接口返回完整数据：", res);
    // 替换为：直接打印 res.data（展开的后端返回数据）
    console.log("后端返回的核心数据：", res.data);

    const successCount = res.data.success_count || 0;
    alert(`🎉 成功上传${successCount}个文档！现在可以提问了～`);

    await getFileList();

  } catch (err) {
   // 核心修改：打印完整的错误响应
    console.error("完整错误信息：", err);
    // 打印后端返回的具体错误msg（关键！）
    console.error("后端返回的错误内容：", err.response?.data);
    // 友好提示
    const errMsg = err.response?.data?.msg || `请求失败（${err.response?.status}）：${err.message}`;
    alert('上传失败：' + errMsg);
  }
  e.target.value = '';
};

// 3. 删除指定文件（需后端配合实现删除接口）
const handleDeleteFile = async (fileName) => {
  if (!confirm(`确定要删除「${fileName}」吗？删除后无法恢复！`)) return;

  try {
    console.log(fileName)
    // 注意：需后端提供删除接口，传递文件名/文件ID
    const res = await deleteDocument({'file_name':fileName})
    if (res.data.code === 200) {
      // 重新获取文件列表
      getFileList();
    } else {
      alert(`删除失败：${res.data.msg}`);
    }
  } catch (err) {
    console.error('文件删除报错：', err);
    alert(`删除失败：${err.response?.data?.msg || err.message}`);
  }
};
</script>

<style scoped>
.page-wrapper {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center; /* 改为垂直居中 */
  padding: 20px;
  background-color: #f5f7fa;
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.file-manager-container {
  width: 100%;
  max-width: 800px;
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  padding: 24px;
}

.file-manager-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
  flex-wrap: nowrap; /* 防止换行导致重叠 */
  gap: 16px; /* 增加间距 */
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-shrink: 0; /* 防止被压缩 */
}

.back-btn {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background-color: #fff;
  color: #606266;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap; /* 防止文字换行 */
}

.back-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.file-manager-header h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
  white-space: nowrap; /* 防止标题换行 */
}

.upload-area {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap; /* 小屏幕自动换行 */
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
  white-space: nowrap; /* 防止按钮文字换行 */
}

.primary-btn {
  background-color: #409eff;
  color: white;
}

.primary-btn:hover {
  background-color: #66b1ff;
}

.danger-btn {
  background-color: #f56c6c;
  color: white;
}

.danger-btn:hover {
  background-color: #f78989;
}

.tip-text {
  font-size: 12px;
  color: #909399;
  white-space: nowrap; /* 防止提示文字换行 */
}

.file-list-section {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #909399;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: #606266;
}

.loading-spinner {
  width: 24px;
  height: 24px;
  border: 3px solid #ebeef5;
  border-top: 3px solid #409eff;
  border-radius: 50%;
  margin: 0 auto 12px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.file-list-header {
  display: flex;
  justify-content: space-between;
  padding: 12px 20px;
  background-color: #fafafa;
  font-weight: 500;
  color: #606266;
  border-bottom: 1px solid #e4e7ed;
}

.file-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  border-bottom: 1px solid #ebeef5;
  transition: background-color 0.2s;
}

.file-item:hover {
  background-color: #fafafa;
}

.file-item:last-child {
  border-bottom: none;
}

.file-name {
  flex: 1;
  color: #303133;
  word-break: break-all;
}

.file-count {
  padding: 12px 20px;
  text-align: right;
  font-size: 12px;
  color: #909399;
  background-color: #fafafa;
}
</style>