<template>
  <div style="height: 100vh; display: flex; justify-content: center; align-items: center">
    <div class="login-box">
      <h1 style="text-align: center; font-size: 28px">实验室预约系统</h1>
      <div style="margin-top: 5px; margin-bottom: 20px">基于agent智能预约系统</div>

      <el-form ref="formRef" :rules="rules" :model="form" label-width="0px" style="width: 100%">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            size="large"
            placeholder="请输入账号"
            prefix-icon="User"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            size="large"
            placeholder="请输入密码"
            :prefix-icon="Lock"
            show-password
          />
        </el-form-item>
      </el-form>
      <div>
        <el-button
          type="primary"
          size="large"
          style="width: 100%"
          @click="login"
          :loading="loadingValue"
        >
          登录
        </el-button>
        <div style="text-align: right; margin-top: 10px">
          还没有账号？请<router-link style="color: var(--el-color-primary)" to="/register"
            >注册</router-link
          >
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { loginApi } from '@/api/auth'
import { useUser } from '@/utils/user'

const router = useRouter()
const loadingValue = ref(false)
const { saveLoginData } = useUser()

const formRef = ref()

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const form = reactive({
  username: '',
  password: ''
})

const login = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loadingValue.value = true

  try {
    const res = await loginApi(form)
    if (res.code === 200) {
      saveLoginData(res.data)
      ElMessage.success('登录成功')
      await router.push({ path: '/manager/home' })
    }
  } finally {
    loadingValue.value = false
  }
}
</script>

<style scoped>
.login-box {
  width: 380px;
  border-radius: 8px;
  box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
  padding: 30px;
  text-align: center;
}
</style>
