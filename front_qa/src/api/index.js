// 引入 axios 用于发送请求
import axios from 'axios';

// 配置后端基础地址（和 Django 启动地址一致）
const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/',
  timeout: 60000, // 大模型回答可能慢，超时设为60秒
  headers: {
    'Content-Type': 'application/json'
  }
});
// 定义请求后端 hello 接口的函数
export const callHelloWorld = () => {
    // 发送 GET 请求到 /api/hello/ 接口
    return api.get('hello/');
};

// 上传文档接口
export const uploadDocument = (formData) => {
  return api.post('upload/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data' // 上传文件需改Content-Type
    }
  });
};

// 发送聊天消息接口
export const sendChatMessage = (data) => {
  // 显式指定请求头为JSON，确保axios正确序列化参数
  return api.post('chat/', data, {
    headers: {
      'Content-Type': 'application/json;charset=utf-8'
    }
  });
};
export const getMessage = () =>{
  return api.get('gdocuments/')
}

export const deleteDocument = (data) =>{
  return api.post('delete_document/',data,{
    headers: {
      'Content-Type': 'application/json;charset=utf-8'
    }
  })
}

export default api;

