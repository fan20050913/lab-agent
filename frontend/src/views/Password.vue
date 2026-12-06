<template>
  <div style="width: 50%">
    <el-card style="max-width: 480px">
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>个人信息</span>
        </div>
      </template>
      <el-form
        ref="formRef"
        :rules="rules"
        :model="form"
        label-width="80px"
        style="width: 100%; padding-right: 50px"
      >
        <el-form-item label="原密码" label-width="90px" prop="oldPassword">
          <el-input
            v-model="form.oldPassword"
            type="password"
            placeholder="请输入原密码"
            show-password
          ></el-input>
        </el-form-item>

        <el-form-item label="新密码" label-width="90px" prop="newPassword">
          <el-input
            v-model="form.newPassword"
            type="password"
            placeholder="请输入新密码"
            show-password
          ></el-input>
        </el-form-item>

        <el-form-item label="确认新密码" label-width="90px" prop="confirmPassword" la>
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请输入新密码"
            show-password
          ></el-input>
        </el-form-item>

        <el-button
          type="primary"
          @click="handleSubmit"
          :loading="submitting"
          style="margin-left: 80px"
          >保存修改</el-button
        >
      </el-form>
    </el-card>
  </div>
</template>
<script setup>
import { updatePassword } from '@/api/user'
import { ElMessage } from 'element-plus'
import { ref, reactive } from 'vue'
import { logout } from '@/utils/auth'
import { useRouter } from 'vue-router'
const router = useRouter()

const submitting = ref(false)
const formRef = ref(null)

const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== form.newPassword) {
    callback(new Error('两次输入密码不一致!'))
  } else {
    callback()
  }
}

const rules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [{ required: true, message: '请输入新密码', trigger: 'blur' }],
  confirmPassword: [{ validator: validatePass, message: '请输入确认新密码', trigger: 'blur' }]
}

const form = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const res = await updatePassword({
      old_password: form.oldPassword,
      new_password: form.newPassword
    })
    if (res.code == 200) {
      ElMessage.success('修改成功')
      logout()
      await router.push('/login')
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped></style>
