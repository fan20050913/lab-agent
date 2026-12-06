<template>
  <div style="height: 100vh; display: flex; justify-content: center; align-items: center">
    <div class="register-box">
      <h1 style="text-align: center; font-size: 28px; margin-bottom: 30px">
        欢迎注册实验室预约系统
      </h1>

      <el-form
        ref="formRef"
        :rules="rules"
        :model="form"
        label-width="auto"
        style="max-width: 600px"
      >
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            size="large"
            placeholder="请输入账号"
            :prefix-icon="User"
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
        <el-form-item prop="confirmpassword">
          <el-input
            v-model="form.confirmpassword"
            type="password"
            size="large"
            placeholder="请确认密码"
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
          :loading="loadingValue"
          @click="register"
          >注册</el-button
        >
        <div style="text-align: right; margin-top: 10px">
          已有账号？请<a style="color: var(--el-color-primary)" href="/login">登录</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { registerApi } from '@/api/auth'
import router from '@/router'

const formRef = ref()
const loadingValue = ref(false)

const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else if (value !== form.password) {
    callback(new Error('两次输入不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  confirmpassword: [{ validator: validatePass, trigger: 'blur' }]
}

const form = reactive({
  username: '',
  password: '',
  confirmpassword: ''
})

const register = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loadingValue.value = true
  try {
    const res = await registerApi(form)
    if (res.code === 200) {
      ElMessage.success('注册成功')
      await router.push({ path: '/login' })
    }
  } finally {
    loadingValue.value = false
  }
}
</script>

<style scoped>
.register-box {
  width: 380px;
  border-radius: 8px;
  box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
  padding: 30px;
  text-align: center;
}
</style>
