<template>
  <div>
    <el-card>
      <template #header>
        <div style="font-size: 16px; font-weight: bold">
          <span>实验室管理</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input
          placeholder="请输入名称查询"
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
        <el-table-column prop="name" label="名称" width="180"></el-table-column>
        <el-table-column prop="description" label="简介" width="180"></el-table-column>
        <el-table-column prop="img" label="图片" width="180">
          <template #default="{ row }">
            <div style="height: 50px">
              <img
                v-if="row?.img"
                style="display: block; width: 50px; height: 50px; ""
                :src="row?.img"
                alt=""
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" width="180"></el-table-column>
        <el-table-column prop="capacity" label="容量" width="180"></el-table-column>
        <el-table-column  label="开放时间" width="180">
          <template #default="{ row }">
            <span>{{ row.open_time }}-{{ row.close_time }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '开启' : '关闭' }}</el-tag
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
      
        
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入名称"></el-input>
        </el-form-item>
        <el-form-item label="简介" prop="description">
          <el-input  type="textarea" v-model="form.description" placeholder="请输入简介"></el-input>
        </el-form-item>

        <el-form-item label="图片">
          <el-upload 
            class="avatar-uploader"
            :http-request="handleFileUpload"
            :show-file-list="false"
            :before-upload="beforeAvatarUpload"
            accept="image/jpeg,image/png,image/jpg,image/gif,image/webp"
          >
            <img v-if="form.img" :src="form.img" class="avatar" />
            <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
          </el-upload>
        </el-form-item>

        <el-form-item label="位置" >
          <el-input v-model="form.location" placeholder="请输入位置"></el-input>
        </el-form-item>

        <el-form-item label="容量"  prop="capacity">
          <el-input-number v-model="form.capacity" placeholder="请输入容量"></el-input-number>
        </el-form-item>

        <el-form-item label="开放时间" >
          <el-time-picker
            v-model="form.openTime"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="开放时间"
            style="margin-right: 10px;width: 140px;"
          >
          </el-time-picker>
          <el-time-picker
            v-model="form.closeTime"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="关闭时间"
            style="margin-right: 10px;width: 140px;"
          >
          </el-time-picker>
        </el-form-item>


        
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status" placeholder="请选择角色">
            <el-radio label="正常" :value="1"></el-radio>
            <el-radio label="禁用" :value="0"></el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" :loading="formloading" @click="handlerSave">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<script setup>
import { getLabPageList, updateLabApi, createLabApi, deleteLabApi } from '@/api/lab'
import { ref, reactive, onMounted } from 'vue'
import { Search, Plus, Edit, Delete } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { uploadFileApi } from '@/api/file'

const loading = ref(false)
const formRef = ref()
const formloading = ref(false)

const form = reactive({
  name: '',
  description: '',
  img: '',
  location: '',
  capacity: 0,
  openTime: '',
  closeTime: '',
  status: 1
})


const rules = reactive({
  name:[{ required: true, message: '请输实验室名称', trigger: 'blur' }],
  capacity:[{ required: true, message: '请输入实验室容量', trigger: 'blur' }],
  
})

const dialogVisible = ref(false)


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
    const res = await getLabPageList({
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
    name: '',
    description: '',
    img: '',
    location: '',
    capacity: 20,
    openTime: '08:00',
    closeTime: '18:00',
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
    const submitData = {
      ...form,
      open_time: form.openTime,
      close_time: form.closeTime
    }
    const res = form.id ? await updateLabApi(form.id, submitData) : await createLabApi(submitData)
    if (res.code === 200) {
      dialogVisible.value = false
      ElMessage.success(form.id ? '编辑成功' : '新增成功')
    }
  } finally {
    formloading.value = false
  }
  load()
}

const handlerEdit = (row) => {
  resetForm()
  Object.assign(form, {
    id: row.id,
    name: row.name,
    description: row.description,
    img: row.img,
    location: row.location,
    capacity: row.capacity,
    openTime: row.open_time,
    closeTime: row.close_time,
    status: row.status
   
  })
  dialogVisible.value = true
}

const handlerDelete = (row) => {
  ElMessageBox.confirm('确定删除实验室：[${row.name}]吗？', '确认删除', { type: 'warning' }).then(
    async () => {
      const res = await deleteLabApi(row.id)
      if (res.code === 200) {
        ElMessage.success('删除成功')
        load()
      }
    }
  )
}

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

const handleFileUpload = async ({ file }) => {
  try {
    const res = await uploadFileApi(file)
    if (res.code === 200) {
      form.img = res.data.url
    }
  } catch (err) {
    console.log(err)
  }
}

onMounted(() => {
  load()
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

