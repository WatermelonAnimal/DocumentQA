import { createRouter, createWebHistory } from 'vue-router'
import HelloWorld from "@/components/HelloWorld.vue";
import testt from "@/components/testt.vue";
import ChatBot from "@/components/ChatBot.vue";
import DocumentLibrary from "@/components/DocumentLibrary.vue";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: testt,
    },
    {
      path:'/hello',
      name: 'hello',
      component:HelloWorld
    },
    {
      path: '/chatbot',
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
