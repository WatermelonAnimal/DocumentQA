import { createRouter, createWebHistory } from 'vue-router'
import ChatBot from "@/components/ChatBot.vue";
import DocumentLibrary from "@/components/DocumentLibrary.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'ChatBot',
      component: ChatBot
    },
    {
      path: '/document_library',
      name: 'DocumentLibrary',
      component:DocumentLibrary
    }
  ],
})

export default router
