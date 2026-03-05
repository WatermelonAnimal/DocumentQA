<template>
  <div class="hello-container" style="padding: 50px;">
    <!-- 点击按钮触发请求 -->
    <button
      @click="sendRequest"
      style="padding: 10px 20px; font-size: 16px; cursor: pointer;"
    >
      点击触发后端打印 hello_world
    </button>

    <!-- 显示请求结果 -->
    <div style="margin-top: 20px; font-size: 14px; color: #333;">
      {{ responseMessage }}
    </div>
  </div>
</template>

<script setup>
// 导入 Vue 响应式变量和生命周期
import { ref } from 'vue';
// 导入我们定义的请求函数
import { callHelloWorld } from '../api/index.js';

// 定义响应式变量，用于显示后端返回的信息
const responseMessage = ref('');

// 定义点击按钮的事件函数
const sendRequest = async () => {
  try {
    // 发送请求到后端
    const res = await callHelloWorld();
    // 把后端返回的信息显示在页面上
    responseMessage.value = res.data.message;
  } catch (error) {
    // 捕获错误（比如后端没启动、跨域问题）
    responseMessage.value = `请求失败：${error.message}`;
    console.error('请求出错：', error);
  }
};
</script>