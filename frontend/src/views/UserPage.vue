<template>
  <div>
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>用户信息</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input
          placeholder="请输入账号或名称查询"
          v-model="params.keywords"
          style="width: 240px; margin-right: 8px"
          @keyup.enter="handlerSeach"
          clearable
          @clear="handlerSeach"
        ></el-input>
        <el-button type="primary" :icon="Search" style="margin-left: 10px" @click="handlerSeach"
          >查询</el-button
        >
        <el-button type="success" style="margin-left: 10px" :icon="Plus" @click="handlerCreate"
          >新增</el-button
        >
      </div>
      <el-table
        :header-cell-style="{ backgroundColor: '#f5f7fa', color: '#222' }"
        :data="tableData"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="username" label="账号" width="180"></el-table-column>
        <el-table-column prop="name" label="姓名" width="180"></el-table-column>
        <el-table-column prop="avatar" label="头像" width="180">
          <template #default="{ row }">
            <div style="height: 50px">
              <img
                v-if="row?.avatar"
                style="display: block; width: 50px; height: 50px; border-radius: 50%"
                :src="row?.avatar"
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" width="180"></el-table-column>
        <el-table-column prop="phone" label="手机号" width="180"></el-table-column>

        <el-table-column prop="role" label="角色">
          <template #default="{ row }">
            {{ row.role === 'admin' ? '管理员' : '学生' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '正常' : '禁用' }}</el-tag
            >
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160px">
          <template #default="{ row }">
            <el-button type="primary" text bg @click="handlerEdit(row)">编辑</el-button>
            <el-button type="danger" text bg @click="handlerDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 10px; display: flex; justify-content: end">
        <el-pagination
          background
          v-model:current-page="params.page"
          v-model:page-size="params.pageSize"
          layout="prev, pager, next"
          :total="total"
          :page-size="params.pageSize"
          :current-page="params.page"
          @current-change="load"
        ></el-pagination>
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑用户' : '新增用户'" width="450">
      <el-form
        ref="formRef"
        :rules="rules"
        :model="form"
        label-width="80px"
        style="width: 100%; padding-right: 30px; padding-top: 15px"
        v-model="loading"
      >
        <el-form-item label="账号" prop="username">
          <el-input
            :disabled="!!form.id"
            v-model="form.username"
            placeholder="请输入账号"
          ></el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" placeholder="请输入名称"></el-input>
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入名称"></el-input>
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="form.role" placeholder="请选择角色">
            <el-option label="管理员" value="admin"></el-option>
            <el-option label="学生" value="student"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" placeholder="请输入邮箱"></el-input>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号"></el-input>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status" placeholder="请选择角色">
            <el-radio label="正常" :value="1"></el-radio>
            <el-radio label="禁用" :value="0"></el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button>取消</el-button>
        <el-button type="primary" :loading="formloading" @click="handlerSave">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { getUserPageList, updateUserApi, createUserApi, deleteUserApi } from '@/api/user'
import { ref, reactive, onMounted } from 'vue'
import { Search, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const formRef = ref()
const formloading = ref(false)

const rules = reactive({
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 3, max: 10, message: '密码长度在3到10之间', trigger: 'blur' }
  ],
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  email: [{ type: 'email', required: true, message: '请输入邮箱或邮箱错误', trigger: 'blur' }],
  phone: [{ pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }]
})

const dialogVisible = ref(false)
const form = reactive({
  username: '',
  password: '',
  name: '',
  email: '',
  phone: '',
  role: 'student',
  status: 1
})

const params = reactive({
  page: 1,
  pageSize: 10,
  keywords: ''
})

const tableData = ref([])
const total = ref(0)

const load = async () => {
  loading.value = true
  try {
    const res = await getUserPageList({
      page: params.page,
      page_size: params.pageSize,
      keywords: params.keywords
    })
    if (res.code === 200) {
      tableData.value = res.data?.list
      total.value = res.data?.total
    }
  } finally {
    loading.value = false
  }
}

const handlerSeach = () => {
  params.page = 1
  load()
}

const resetForm = () => {
  Object.assign(form, {
    id: null,
    username: '',
    password: '',
    name: '',
    email: '',
    phone: '',
    role: 'student',
    status: 1
  })
}

const handlerCreate = () => {
  resetForm()
  dialogVisible.value = true
}

const handlerSave = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  formloading.value = true
  try {
    const res = form.id ? await updateUserApi(form.id, form) : await createUserApi(form)
    if (res.code === 200) {
      dialogVisible.value = true
      ElMessage.success(form.id ? '编辑成功' : '新增成功')
    }
  } finally {
    formloading.value = false
  }
}

const handlerEdit = (row) => {
  resetForm()
  Object.assign(form, {
    id: row.id,
    username: row.username,
    password: row.password,
    name: row.name,
    email: row.email,
    phone: row.phone,
    role: row.role,
    status: row.status
  })
  dialogVisible.value = true
}

const handlerDelete = (row) => {
  ElMessageBox.confirm('确定删除[${row.username}]吗？', '确认删除', { type: 'warning' }).then(
    async () => {
      const res = await deleteUserApi(row.id)
      if (res.code === 200) {
        ElMessage.success('删除成功')
        load()
      }
    }
  )
}

onMounted(() => {
  load()
})
</script>
<style scoped></style>
