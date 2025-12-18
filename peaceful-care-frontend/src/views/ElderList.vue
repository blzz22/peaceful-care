<script setup>
import { ref, onMounted } from 'vue'
import { useElderStore } from '../stores/elder'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Search } from '@element-plus/icons-vue'

const elderStore = useElderStore()
const elders = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const dialogVisible = ref(false)
const editForm = ref({
  name: '',
  gender: '男',
  birth_date: '',
  id_card: '',
  room_number: '',
  contact_name: '',
  contact_phone: '',
  health_notes: '',
  status: 'active'
})
const currentElderId = ref(null)

// 初始化数据
onMounted(async () => {
  await fetchElders()
})

// 获取老人列表
const fetchElders = async () => {
  loading.value = true
  try {
    elders.value = await elderStore.fetchElders()
  } catch (error) {
    ElMessage.error('获取老人信息失败')
  } finally {
    loading.value = false
  }
}

// 搜索老人
const handleSearch = () => {
  // 这里可以实现前端搜索逻辑，或者调用后端搜索接口
  // 目前先用前端搜索
  const keyword = searchKeyword.value.toLowerCase()
  if (!keyword) {
    fetchElders()
    return
  }
  // 可以根据需要添加更多搜索字段
  elders.value = elderStore.elders.filter(elder => 
    elder.name.toLowerCase().includes(keyword) ||
    elder.room_number.includes(keyword)
  )
}

// 打开添加对话框
const openAddDialog = () => {
  currentElderId.value = null
  editForm.value = {
    name: '',
    gender: '男',
    birth_date: '',
    id_card: '',
    room_number: '',
    contact_name: '',
    contact_phone: '',
    health_notes: '',
    status: 'active'
  }
  dialogVisible.value = true
}

// 打开编辑对话框
const openEditDialog = (elder) => {
  currentElderId.value = elder.id
  // 复制对象，避免直接修改
  editForm.value = {
    name: elder.name,
    gender: elder.gender,
    birth_date: elder.birth_date ? new Date(elder.birth_date).toISOString().split('T')[0] : '',
    id_card: elder.id_card,
    room_number: elder.room_number,
    contact_name: elder.contact_name,
    contact_phone: elder.contact_phone,
    health_notes: elder.health_notes,
    status: elder.status
  }
  dialogVisible.value = true
}

// 保存老人信息
const handleSave = async () => {
  // 简单验证
  if (!editForm.value.name || !editForm.value.room_number || !editForm.value.contact_name || !editForm.value.contact_phone) {
    ElMessage.warning('请填写必填项')
    return
  }

  try {
    if (currentElderId.value) {
      // 更新老人信息
      await elderStore.updateElder(currentElderId.value, editForm.value)
      ElMessage.success('更新成功')
    } else {
      // 添加老人信息
      await elderStore.createElder(editForm.value)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    await fetchElders()
  } catch (error) {
    ElMessage.error('操作失败，请稍后重试')
  }
}

// 删除老人信息
const handleDelete = async (elder) => {
  try {
    await ElMessageBox.confirm('确定要删除这位老人的信息吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await elderStore.deleteElder(elder.id)
    ElMessage.success('删除成功')
    await fetchElders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}
</script>

<template>
  <div class="elder-list">
    <div class="page-header">
      <h2>老人信息管理</h2>
      <div class="header-actions">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索姓名或房间号"
          prefix-icon="Search"
          style="width: 200px; margin-right: 10px;"
        >
        </el-input>
        <el-button type="primary" @click="handleSearch">搜索</el-button>
        <el-button type="success" @click="openAddDialog">
          <el-icon><Plus /></el-icon>
          添加老人
        </el-button>
      </div>
    </div>

    <div class="table-container">
      <el-table :data="elders" stripe border style="width: 100%" :loading="loading">
        <el-table-column prop="id" label="ID" width="80" align="center"></el-table-column>
        <el-table-column prop="name" label="姓名" width="100" align="center"></el-table-column>
        <el-table-column prop="gender" label="性别" width="80" align="center">
          <template #default="scope">{{ scope.row.gender }}</template>
        </el-table-column>
        <el-table-column prop="birth_date" label="出生日期" width="150" align="center">
          <template #default="scope">
            {{ scope.row.birth_date ? new Date(scope.row.birth_date).toLocaleDateString() : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="id_card" label="身份证号" width="180"></el-table-column>
        <el-table-column prop="room_number" label="房间号" width="100" align="center"></el-table-column>
        <el-table-column prop="contact_name" label="联系人" width="120" align="center"></el-table-column>
        <el-table-column prop="contact_phone" label="联系电话" width="150"></el-table-column>
        <el-table-column prop="health_notes" label="健康备注" min-width="200"></el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
              {{ scope.row.status === 'active' ? '在院' : '已出院' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center">
          <template #default="scope">
            <el-button size="small" type="primary" @click="openEditDialog(scope.row)" style="margin-right: 5px;">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(scope.row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="currentElderId ? '编辑老人信息' : '添加老人信息'"
      width="600px"
    >
      <el-form label-width="100px" style="margin-top: 20px;">
        <el-form-item label="姓名" required>
          <el-input v-model="editForm.name" placeholder="请输入姓名"></el-input>
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="editForm.gender">
            <el-radio label="男">男</el-radio>
            <el-radio label="女">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="出生日期">
          <el-date-picker
            v-model="editForm.birth_date"
            type="date"
            placeholder="选择出生日期"
            style="width: 100%;"
          ></el-date-picker>
        </el-form-item>
        <el-form-item label="身份证号">
          <el-input v-model="editForm.id_card" placeholder="请输入身份证号"></el-input>
        </el-form-item>
        <el-form-item label="房间号" required>
          <el-input v-model="editForm.room_number" placeholder="请输入房间号"></el-input>
        </el-form-item>
        <el-form-item label="联系人" required>
          <el-input v-model="editForm.contact_name" placeholder="请输入联系人姓名"></el-input>
        </el-form-item>
        <el-form-item label="联系电话" required>
          <el-input v-model="editForm.contact_phone" placeholder="请输入联系电话"></el-input>
        </el-form-item>
        <el-form-item label="健康备注">
          <el-input
            v-model="editForm.health_notes"
            type="textarea"
            :rows="3"
            placeholder="请输入健康备注信息"
          ></el-input>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status" style="width: 100%;">
            <el-option label="在院" value="active"></el-option>
            <el-option label="已出院" value="left"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleSave">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.elder-list {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
}

.table-container {
  background-color: white;
  border-radius: 8px;
  padding: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}
</style>