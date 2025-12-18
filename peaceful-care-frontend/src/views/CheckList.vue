<script setup>
import { ref, onMounted } from 'vue'
import { useCheckStore } from '../stores/check'
import { useElderStore } from '../stores/elder'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Download } from '@element-plus/icons-vue'

const checkStore = useCheckStore()
const elderStore = useElderStore()
const checks = ref([])
const elders = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const currentDate = ref(new Date().toISOString().split('T')[0])
const editForm = ref({
  elder_id: null,
  check_date: currentDate.value,
  body_temp: 36.5,
  systolic_bp: 120,
  diastolic_bp: 80,
  heart_rate: null,
  medication_taken: true,
  remarks: ''
})
const currentCheckId = ref(null)

// 初始化数据
onMounted(async () => {
  await fetchElders()
  await fetchChecks()
})

// 获取老人列表
const fetchElders = async () => {
  try {
    elders.value = await elderStore.fetchElders()
  } catch (error) {
    ElMessage.error('获取老人信息失败')
  }
}

// 获取健康检查记录
const fetchChecks = async () => {
  loading.value = true
  try {
    checks.value = await checkStore.fetchChecks(currentDate.value)
  } catch (error) {
    ElMessage.error('获取健康检查记录失败')
  } finally {
    loading.value = false
  }
}

// 打开添加对话框
const openAddDialog = () => {
  currentCheckId.value = null
  editForm.value = {
    elder_id: null,
    check_date: currentDate.value,
    body_temp: 36.5,
    systolic_bp: 120,
    diastolic_bp: 80,
    heart_rate: null,
    medication_taken: true,
    remarks: ''
  }
  dialogVisible.value = true
}

// 打开编辑对话框
const openEditDialog = (check) => {
  currentCheckId.value = check.id
  editForm.value = {
    elder_id: check.elder_id,
    check_date: check.check_date ? new Date(check.check_date).toISOString().split('T')[0] : currentDate.value,
    body_temp: check.body_temp,
    systolic_bp: check.systolic_bp,
    diastolic_bp: check.diastolic_bp,
    heart_rate: check.heart_rate,
    medication_taken: check.medication_taken,
    remarks: check.remarks
  }
  dialogVisible.value = true
}

// 保存健康检查记录
const handleSave = async () => {
  // 简单验证
  if (!editForm.value.elder_id) {
    ElMessage.warning('请选择老人')
    return
  }
  if (!editForm.value.body_temp || !editForm.value.systolic_bp || !editForm.value.diastolic_bp) {
    ElMessage.warning('请填写必填的健康指标')
    return
  }

  try {
    if (currentCheckId.value) {
      // 更新健康检查记录
      await checkStore.updateCheck(currentCheckId.value, editForm.value)
      ElMessage.success('更新成功')
    } else {
      // 添加健康检查记录
      await checkStore.createCheck(editForm.value)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    await fetchChecks()
  } catch (error) {
    ElMessage.error('操作失败，请稍后重试')
  }
}

// 删除健康检查记录
const handleDelete = async (check) => {
  try {
    await ElMessageBox.confirm('确定要删除这条健康检查记录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await checkStore.deleteCheck(check.id)
    ElMessage.success('删除成功')
    await fetchChecks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 导出健康检查记录
const handleExport = async () => {
  try {
    await checkStore.exportChecks(currentDate.value)
    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败，请稍后重试')
  }
}

// 根据老人ID获取老人姓名
const getElderName = (elderId) => {
  const elder = elders.value.find(e => e.id === elderId)
  return elder ? elder.name : '未知老人'
}

// 根据老人ID获取老人房间号
const getElderRoom = (elderId) => {
  const elder = elders.value.find(e => e.id === elderId)
  return elder ? elder.room_number : ''
}
</script>

<template>
  <div class="check-list">
    <div class="page-header">
      <h2>健康检查记录</h2>
      <div class="header-actions">
        <el-date-picker
          v-model="currentDate"
          type="date"
          placeholder="选择日期"
          style="width: 180px; margin-right: 10px;"
        ></el-date-picker>
        <el-button type="primary" @click="fetchChecks">查询</el-button>
        <el-button type="success" @click="openAddDialog">
          <el-icon><Plus /></el-icon>
          添加记录
        </el-button>
        <el-button type="info" @click="handleExport">
          <el-icon><Download /></el-icon>
          导出记录
        </el-button>
      </div>
    </div>

    <div class="table-container">
      <el-table :data="checks" stripe border style="width: 100%" :loading="loading">
        <el-table-column prop="id" label="ID" width="80" align="center"></el-table-column>
        <el-table-column label="老人姓名" width="120" align="center">
          <template #default="scope">{{ getElderName(scope.row.elder_id) }}</template>
        </el-table-column>
        <el-table-column label="房间号" width="100" align="center">
          <template #default="scope">{{ getElderRoom(scope.row.elder_id) }}</template>
        </el-table-column>
        <el-table-column prop="check_date" label="检查日期" width="150" align="center">
          <template #default="scope">
            {{ scope.row.check_date ? new Date(scope.row.check_date).toLocaleDateString() : '' }}
          </template>
        </el-table-column>
        <el-table-column prop="body_temp" label="体温(℃)" width="100" align="center"></el-table-column>
        <el-table-column label="血压(mmHg)" width="150" align="center">
          <template #default="scope">{{ scope.row.systolic_bp }}/{{ scope.row.diastolic_bp }}</template>
        </el-table-column>
        <el-table-column prop="heart_rate" label="心率(次/分)" width="120" align="center">
          <template #default="scope">{{ scope.row.heart_rate || '-' }}</template>
        </el-table-column>
        <el-table-column prop="medication_taken" label="服药情况" width="120" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.medication_taken ? 'success' : 'warning'">
              {{ scope.row.medication_taken ? '已服药' : '未服药' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remarks" label="备注" min-width="200"></el-table-column>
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
      :title="currentCheckId ? '编辑健康检查记录' : '添加健康检查记录'"
      width="600px"
    >
      <el-form label-width="100px" style="margin-top: 20px;">
        <el-form-item label="选择老人" required>
          <el-select v-model="editForm.elder_id" placeholder="请选择老人" style="width: 100%;">
            <el-option
              v-for="elder in elders"
              :key="elder.id"
              :label="`${elder.name} (${elder.room_number})`"
              :value="elder.id"
            ></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="检查日期">
          <el-date-picker
            v-model="editForm.check_date"
            type="date"
            placeholder="选择检查日期"
            style="width: 100%;"
          ></el-date-picker>
        </el-form-item>
        <el-form-item label="体温(℃)" required>
          <el-input-number v-model="editForm.body_temp" :min="35" :max="42" :step="0.1" style="width: 100%;"></el-input-number>
        </el-form-item>
        <el-form-item label="收缩压(mmHg)" required>
          <el-input-number v-model="editForm.systolic_bp" :min="60" :max="200" style="width: 100%;"></el-input-number>
        </el-form-item>
        <el-form-item label="舒张压(mmHg)" required>
          <el-input-number v-model="editForm.diastolic_bp" :min="40" :max="130" style="width: 100%;"></el-input-number>
        </el-form-item>
        <el-form-item label="心率(次/分)">
          <el-input-number v-model="editForm.heart_rate" :min="40" :max="200" style="width: 100%;"></el-input-number>
        </el-form-item>
        <el-form-item label="服药情况">
          <el-switch v-model="editForm.medication_taken" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="editForm.remarks"
            type="textarea"
            :rows="3"
            placeholder="请输入备注信息"
          ></el-input>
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
.check-list {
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