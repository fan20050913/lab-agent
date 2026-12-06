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
        v-model="loading"
      >
        <el-form-item label="头像">
          <el-upload 
            class="avatar-uploader"
            :http-request="handleFileUpload"
            :show-file-list="false"
            :before-upload="beforeAvatarUpload"
            accept="image/jpeg,image/png,image/jpg,image/gif,image/webp"
          >
            <img v-if="form.avatar" :src="form.avatar" class="avatar" />
            <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
          </el-upload>
        </el-form-item>

        <el-form-item label="账号" prop="username">
          <el-input disabled v-model="form.username" placeholder="请输入账号"></el-input>
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入名称"></el-input>
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-input disabled :model-value="roleLabel" placeholder="请输入角色"></el-input>
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱"></el-input>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号"></el-input>
        </el-form-item>
        <el-button type="primary" @click="handleSubmit" :loading="submitting" style="margin-left: 80px;">保存修改</el-button>
      </el-form>
    </el-card>
  </div>
</template>
<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { getUserInfo, updateUserInfo } from '@/api/user'
import { useUser } from '@/utils/user'
import { ElMessage } from 'element-plus'
import { uploadFileApi } from '@/api/file'

const { updateUser } = useUser()

const loading = ref(false)
const submitting = ref(false)

const formRef = ref()

const form = reactive({
  username: '',
  name: '',
  role: '',
  email: '',
  phone: '',
  avatar: ''
})

const roleLabel = computed(() => {
  return form.role === 'admin' ? '管理员' : form.role === 'student' ? '学生' : '未知'
})

const beforeAvatarUpload = (file) => {
  const imagesTypes = ['image/jpeg', 'image/png', 'image/jpg', 'image/gif', 'image/webp']
  if (!imagesTypes.includes(file.type)) {
    ElMessage.error('上传头像图片只能是 JPG/PNG/JPEG/GIF/WEBP 格式!')
    return false
  }
  if (file.size / 1024 / 1024 > 2) {
    ElMessage.error('上传头像图片大小不能超过 2MB!')
    return false
  }
  return true
}

const rules = reactive({
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  email: [{ type: 'email', required: true, message: '请输入邮箱或邮箱错误', trigger: 'blur' }],
  phone: [{ pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }]
})

const loadUserInfo = async () => {
  loading.value = true
  try {
    const res = await getUserInfo()
    if (res.code === 200) {
      Object.assign(form, res.data)
    }
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const res = await updateUserInfo(form)
    if (res.code === 200) {
      updateUser(res.data)
      ElMessage.success('保存成功')
    }
  } finally {
    submitting.value = false
  }
}

const handleFileUpload = async ({ file }) => {
  try {
    const res = await uploadFileApi(file)
    if (res.code === 200) {
      form.avatar = res.data.url
    }
  } catch (err) {
    console.log(err)
  }
}

onMounted(() => {
  loadUserInfo()
})
</script>

<style scoped>
.avatar-uploader .avatar {
  width: 120px;
  height: 120px;
  display: block;
}
</style>
<style>
.avatar-uploader .el-upload {
  border: 1px dashed var(--el-border-color);
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}
.avatar-uploader .el-upload:hover {
  border-color: var(--el-color-primary);
}
.el-icon.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  text-align: center;
}
</style>
