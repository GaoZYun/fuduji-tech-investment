const { createApp, ref, reactive, onMounted, computed } = Vue;
const { createRouter, createWebHistory } = VueRouter;
const { ElMessage, ElMessageBox } = ElementPlus;

// 配置 axios
axios.defaults.baseURL = 'http://127.0.0.1:5000';

// 登录组件
const Login = {
    template: `
        <div class="login-container">
            <div class="login-card">
                <div class="login-title">光伏项目管理系统</div>
                
                <!-- 登录表单 -->
                <div v-show="!showRegister">
                    <el-form :model="loginForm" :rules="rules" ref="loginFormRef">
                        <el-form-item prop="username">
                            <el-input
                                v-model="loginForm.username"
                                placeholder="用户名"
                                size="large">
                            </el-input>
                        </el-form-item>
                        <el-form-item prop="password">
                            <el-input
                                v-model="loginForm.password"
                                type="password"
                                placeholder="密码"
                                size="large"
                                @keyup.enter="handleLogin">
                            </el-input>
                        </el-form-item>
                        <el-form-item>
                            <el-button type="primary" size="large" style="width: 100%" :loading="loading" @click="handleLogin">
                                登录
                            </el-button>
                        </el-form-item>
                    </el-form>
                    <div style="text-align: center; margin-top: 20px;">
                        <el-link type="primary" @click="showRegister = true">
                            注册新用户
                        </el-link>
                    </div>
                </div>
                
                <!-- 注册表单 -->
                <div v-show="showRegister">
                    <div style="font-size: 16px; margin-bottom: 15px; text-align: center; color: #409EFF;">用户注册</div>
                    <el-form :model="registerForm" ref="registerFormRef">
                        <el-form-item>
                            <el-input v-model="registerForm.username" placeholder="用户名" clearable></el-input>
                        </el-form-item>
                        <el-form-item>
                            <el-input v-model="registerForm.email" placeholder="邮箱（可选）" clearable></el-input>
                        </el-form-item>
                        <el-form-item>
                            <el-input v-model="registerForm.password" type="password" placeholder="密码" clearable></el-input>
                        </el-form-item>
                        <el-form-item>
                            <el-button type="success" size="large" style="width: 100%" :loading="registerLoading" @click="handleRegister">
                                {{ registerLoading ? '注册中...' : '注册' }}
                            </el-button>
                        </el-form-item>
                    </el-form>
                    <div style="text-align: center; margin-top: 20px;">
                        <el-link type="primary" @click="showRegister = false">
                            返回登录
                        </el-link>
                    </div>
                </div>
            </div>
        </div>
    `,
    setup() {
        const loginForm = reactive({
            username: '',
            password: ''
        });
        
        const registerForm = reactive({
            username: '',
            email: '',
            password: ''
        });
        
        const rules = {
            username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
            password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
        };
        
        const loading = ref(false);
        const registerLoading = ref(false);
        const showRegister = ref(false);
        
        const handleLogin = async () => {
            if (!loginForm.username || !loginForm.password) {
                ElMessage.error('请输入用户名和密码');
                return;
            }
            
            loading.value = true;
            try {
                const response = await axios.post('/api/auth/login', loginForm);
                const { access_token, user } = response.data;
                
                localStorage.setItem('access_token', access_token);
                localStorage.setItem('user_info', JSON.stringify(user));
                
                ElMessage.success('登录成功');
                router.push('/');
            } catch (error) {
                const message = error.response?.data?.error || '登录失败';
                ElMessage.error(message);
            } finally {
                loading.value = false;
            }
        };
        
        const handleRegister = async () => {
            if (!registerForm.username || !registerForm.password) {
                ElMessage.error('请输入用户名和密码');
                return;
            }
            
            registerLoading.value = true;
            try {
                await axios.post('/api/auth/register', {
                    username: registerForm.username,
                    email: registerForm.email || null,
                    password: registerForm.password
                });
                
                ElMessage({
                    message: '注册成功！请使用新账户登录',
                    type: 'success',
                    duration: 3000
                });
                showRegister.value = false;
                
                // 清空注册表单
                Object.assign(registerForm, {
                    username: '',
                    email: '',
                    password: ''
                });
                
                // 清空登录表单，让用户重新输入
                Object.assign(loginForm, {
                    username: '',
                    password: ''
                });
            } catch (error) {
                const message = error.response?.data?.error || '注册失败';
                ElMessage.error(message);
            } finally {
                registerLoading.value = false;
            }
        };
        
        return {
            loginForm,
            registerForm,
            rules,
            loading,
            registerLoading,
            showRegister,
            handleLogin,
            handleRegister
        };
    }
};

// 数据管理组件
const DataManagement = {
    template: `
        <div>
            <!-- 头部导航栏 -->
            <div class="main-header">
                <div class="header-left">
                    <div class="logo">
                        <i class="el-icon-sunny" style="margin-right: 8px;"></i>
                        光伏项目管理系统
                    </div>
                </div>
                <div class="header-center">
                    <span class="welcome-text">欢迎使用光伏项目数据管理平台</span>
                </div>
                <div class="header-right">
                    <div class="user-info">
                        <span class="user-name">{{ currentUser.username || 'User' }}</span>
                        <span class="user-role">({{ currentUser.role || '用户' }})</span>
                        <el-button type="text" @click="handleLogout" style="margin-left: 15px; color: #ffffff;">
                            退出登录
                        </el-button>
                    </div>
                </div>
            </div>
            
            <!-- 主要内容区域 -->
            <div class="main-content">
                <div class="toolbar">
                    <div class="toolbar-left">
                        <el-input
                            v-model="searchText"
                            placeholder="搜索品牌、代理商、农户、手机号等..."
                            style="width: 300px;"
                            clearable
                            @input="handleSearch">
                        </el-input>
                        <el-button @click="handleSearch">搜索</el-button>
                    </div>
                    <div class="toolbar-right">
                        <el-button v-if="hasPermission('can_create')" type="primary" @click="showAddDialog">新增数据</el-button>
                        <el-button v-if="hasPermission('can_export')" @click="exportExcel">导出Excel</el-button>
                        <el-button v-if="hasPermission('can_export')" @click="exportPdf">导出PDF</el-button>
                        <el-button v-if="hasPermission('can_manage_users')" type="warning" @click="showUserManagement">用户管理</el-button>
                    </div>
                </div>
            
            <el-table
                :data="tableData"
                v-loading="loading"
                stripe
                border>
                <el-table-column prop="id" label="编号" width="80"></el-table-column>
                <el-table-column prop="brand" label="品牌" width="120"></el-table-column>
                <el-table-column prop="agent" label="代理商" width="120"></el-table-column>
                <el-table-column prop="farmer" label="农户" width="120"></el-table-column>
                <el-table-column prop="phone" label="手机号" width="130"></el-table-column>
                <el-table-column prop="address" label="地址" min-width="150" show-overflow-tooltip></el-table-column>
                <el-table-column prop="salesperson" label="业务员" width="100"></el-table-column>
                <el-table-column prop="survey_status" label="踏勘状态" width="100"></el-table-column>
                <el-table-column prop="component_count" label="组件数" width="80"></el-table-column>
                <el-table-column prop="notes" label="备注" min-width="150" show-overflow-tooltip></el-table-column>
                <el-table-column prop="created_by" label="创建人" width="100"></el-table-column>
                <el-table-column prop="created_at" label="创建时间" width="150">
                    <template #default="scope">
                        {{ formatDate(scope.row.created_at) }}
                    </template>
                </el-table-column>
                <el-table-column label="操作" width="150" fixed="right">
                    <template #default="scope">
                        <el-button v-if="hasPermission('can_edit')" size="small" @click="showEditDialog(scope.row)">编辑</el-button>
                        <el-button v-if="hasPermission('can_delete')" size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
                        <span v-if="!hasPermission('can_edit') && !hasPermission('can_delete')" style="color: #999;">无权限</span>
                    </template>
                </el-table-column>
            </el-table>
            
            <div style="margin-top: 20px; text-align: right;">
                <el-pagination
                    v-model:current-page="pagination.page"
                    v-model:page-size="pagination.per_page"
                    :page-sizes="[10, 20, 50, 100]"
                    :total="pagination.total"
                    layout="total, sizes, prev, pager, next, jumper"
                    @size-change="fetchData"
                    @current-change="fetchData">
                </el-pagination>
            </div>
            
            <!-- 用户管理对话框 -->
            <el-dialog v-model="userManagementVisible" title="用户管理" width="1000px">
                <div style="margin-bottom: 20px;">
                    <el-button type="primary" @click="showAddUserDialog">新增用户</el-button>
                    <el-button @click="showRoleManagement">角色管理</el-button>
                </div>
                
                <el-table :data="userList" v-loading="userLoading" stripe border>
                    <el-table-column prop="id" label="ID" width="80"></el-table-column>
                    <el-table-column prop="username" label="用户名" width="120"></el-table-column>
                    <el-table-column prop="email" label="邮箱" width="180"></el-table-column>
                    <el-table-column prop="role" label="角色" width="120"></el-table-column>
                    <el-table-column prop="is_active" label="状态" width="100">
                        <template #default="scope">
                            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                                {{ scope.row.is_active ? '启用' : '禁用' }}
                            </el-tag>
                        </template>
                    </el-table-column>
                    <el-table-column prop="created_at" label="创建时间" width="150">
                        <template #default="scope">
                            {{ formatDate(scope.row.created_at) }}
                        </template>
                    </el-table-column>
                    <el-table-column label="操作" width="200">
                        <template #default="scope">
                            <el-button size="small" @click="editUser(scope.row)">编辑</el-button>
                            <el-button size="small" :type="scope.row.is_active ? 'warning' : 'success'" 
                                       @click="toggleUserStatus(scope.row)">
                                {{ scope.row.is_active ? '禁用' : '启用' }}
                            </el-button>
                            <el-button size="small" type="danger" @click="deleteUser(scope.row)" 
                                       :disabled="scope.row.username === 'admin'">
                                删除
                            </el-button>
                        </template>
                    </el-table-column>
                </el-table>
            </el-dialog>
            
            <!-- 新增/编辑用户对话框 -->
            <el-dialog v-model="userDialogVisible" :title="isEditUser ? '编辑用户' : '新增用户'" width="600px">
                <el-form :model="userForm" ref="userFormRef" label-width="100px">
                    <el-form-item label="用户名" required>
                        <el-input v-model="userForm.username" :disabled="isEditUser"></el-input>
                    </el-form-item>
                    <el-form-item label="邮箱">
                        <el-input v-model="userForm.email"></el-input>
                    </el-form-item>
                    <el-form-item label="密码" :required="!isEditUser">
                        <el-input v-model="userForm.password" type="password" 
                                  :placeholder="isEditUser ? '留空则不修改密码' : '请输入密码'"></el-input>
                    </el-form-item>
                    <el-form-item label="角色" required>
                        <el-select v-model="userForm.role_id" style="width: 100%">
                            <el-option v-for="role in roleList" :key="role.id" 
                                       :label="role.name" :value="role.id">
                            </el-option>
                        </el-select>
                    </el-form-item>
                    <el-form-item label="状态">
                        <el-switch v-model="userForm.is_active" 
                                   active-text="启用" inactive-text="禁用"></el-switch>
                    </el-form-item>
                </el-form>
                <template #footer>
                    <el-button @click="userDialogVisible = false">取消</el-button>
                    <el-button type="primary" @click="submitUser" :loading="userSubmitLoading">确认</el-button>
                </template>
            </el-dialog>

            <!-- 新增/编辑对话框 -->
            <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑数据' : '新增数据'" width="800px">
                <el-form :model="form" ref="formRef" label-width="100px">
                    <el-row :gutter="20">
                        <el-col :span="12">
                            <el-form-item label="品牌">
                                <el-input v-model="form.brand"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="代理商">
                                <el-input v-model="form.agent"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="农户" required>
                                <el-input v-model="form.farmer"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="手机号">
                                <el-input v-model="form.phone"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="24">
                            <el-form-item label="地址">
                                <el-input v-model="form.address"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="业务员">
                                <el-input v-model="form.salesperson"></el-input>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="踏勘状态">
                                <el-select v-model="form.survey_status" placeholder="选择踏勘状态" style="width: 100%">
                                    <el-option label="未踏勘" value="未踏勘"></el-option>
                                    <el-option label="已踏勘" value="已踏勘"></el-option>
                                    <el-option label="不适用" value="不适用"></el-option>
                                </el-select>
                            </el-form-item>
                        </el-col>
                        <el-col :span="12">
                            <el-form-item label="组件数">
                                <el-input-number v-model="form.component_count" :min="0" style="width: 100%"></el-input-number>
                            </el-form-item>
                        </el-col>
                        <el-col :span="24">
                            <el-form-item label="备注">
                                <el-input v-model="form.notes" type="textarea" :rows="3"></el-input>
                            </el-form-item>
                        </el-col>
                    </el-row>
                </el-form>
                <template #footer>
                    <el-button @click="dialogVisible = false">取消</el-button>
                    <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确认</el-button>
                </template>
            </el-dialog>
            </div>
        </div>
    `,
    setup() {
        const tableData = ref([]);
        const loading = ref(false);
        const dialogVisible = ref(false);
        const isEdit = ref(false);
        const submitLoading = ref(false);
        const searchText = ref('');
        
        const pagination = reactive({
            page: 1,
            per_page: 20,
            total: 0
        });
        
        const form = reactive({
            id: null,
            brand: '',
            agent: '',
            farmer: '',
            phone: '',
            address: '',
            salesperson: '',
            survey_status: '',
            component_count: null,
            notes: ''
        });
        
        const currentUser = ref(JSON.parse(localStorage.getItem('user_info') || '{}'));
        
        // 权限检查函数
        const hasPermission = (permission) => {
            const userInfo = JSON.parse(localStorage.getItem('user_info') || '{}');
            return userInfo.permissions?.[permission] || false;
        };
        
        // 用户管理相关状态
        const userManagementVisible = ref(false);
        const userDialogVisible = ref(false);
        const isEditUser = ref(false);
        const userLoading = ref(false);
        const userSubmitLoading = ref(false);
        const userList = ref([]);
        const roleList = ref([]);
        
        const userForm = reactive({
            id: null,
            username: '',
            email: '',
            password: '',
            role_id: null,
            is_active: true
        });
        
        const fetchData = async () => {
            loading.value = true;
            try {
                const token = localStorage.getItem('access_token');
                const params = {
                    page: pagination.page,
                    per_page: pagination.per_page
                };
                
                if (searchText.value) {
                    params.search = searchText.value;
                }
                
                const response = await axios.get('/api/data/', { 
                    params,
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                tableData.value = response.data.data;
                pagination.total = response.data.pagination.total;
            } catch (error) {
                const message = error.response?.data?.error || '获取数据失败';
                ElMessage.error(message);
                if (error.response?.status === 401) {
                    handleLogout();
                }
            } finally {
                loading.value = false;
            }
        };
        
        const handleSearch = () => {
            pagination.page = 1;
            fetchData();
        };
        
        const showAddDialog = () => {
            isEdit.value = false;
            dialogVisible.value = true;
            resetForm();
        };
        
        const showEditDialog = (row) => {
            isEdit.value = true;
            dialogVisible.value = true;
            Object.assign(form, row);
        };
        
        const resetForm = () => {
            Object.assign(form, {
                id: null,
                brand: '',
                agent: '',
                farmer: '',
                phone: '',
                address: '',
                salesperson: '',
                survey_status: '',
                component_count: null,
                notes: ''
            });
        };
        
        const handleSubmit = async () => {
            if (!form.farmer) {
                ElMessage.error('请输入农户姓名');
                return;
            }
            
            submitLoading.value = true;
            try {
                const token = localStorage.getItem('access_token');
                const config = {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                };
                
                if (isEdit.value) {
                    await axios.put(`/api/data/${form.id}`, form, config);
                    ElMessage.success('数据更新成功');
                } else {
                    await axios.post('/api/data/', form, config);
                    ElMessage.success('数据创建成功');
                }
                
                dialogVisible.value = false;
                fetchData();
            } catch (error) {
                const message = error.response?.data?.error || '操作失败';
                ElMessage.error(message);
            } finally {
                submitLoading.value = false;
            }
        };
        
        const handleDelete = (row) => {
            ElMessageBox.confirm(`确定要删除编号为 ${row.id} 的数据吗？`, '确认删除', {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }).then(async () => {
                try {
                    const token = localStorage.getItem('access_token');
                    await axios.delete(`/api/data/${row.id}`, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    });
                    ElMessage.success('删除成功');
                    fetchData();
                } catch (error) {
                    const message = error.response?.data?.error || '删除失败';
                    ElMessage.error(message);
                }
            });
        };
        
        const exportExcel = async () => {
            try {
                const token = localStorage.getItem('access_token');
                const params = searchText.value ? { search: searchText.value } : {};
                const response = await axios.get('/api/export/excel', {
                    params,
                    headers: {
                        'Authorization': `Bearer ${token}`
                    },
                    responseType: 'blob'
                });
                
                const url = window.URL.createObjectURL(new Blob([response.data]));
                const link = document.createElement('a');
                link.href = url;
                link.setAttribute('download', '项目数据.xlsx');
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                window.URL.revokeObjectURL(url);
                
                ElMessage.success('Excel导出成功');
            } catch (error) {
                const message = error.response?.data?.error || '导出失败';
                ElMessage.error(message);
            }
        };
        
        const exportPdf = async () => {
            try {
                const token = localStorage.getItem('access_token');
                const params = searchText.value ? { search: searchText.value } : {};
                const response = await axios.get('/api/export/pdf', {
                    params,
                    headers: {
                        'Authorization': `Bearer ${token}`
                    },
                    responseType: 'blob'
                });
                
                const url = window.URL.createObjectURL(new Blob([response.data]));
                const link = document.createElement('a');
                link.href = url;
                link.setAttribute('download', '项目数据.pdf');
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                window.URL.revokeObjectURL(url);
                
                ElMessage.success('PDF导出成功');
            } catch (error) {
                const message = error.response?.data?.error || '导出失败';
                ElMessage.error(message);
            }
        };
        
        const handleLogout = () => {
            localStorage.removeItem('access_token');
            localStorage.removeItem('user_info');
            router.push('/login');
            ElMessage.success('已退出登录');
        };
        
        const formatDate = (dateStr) => {
            if (!dateStr) return '';
            return new Date(dateStr).toLocaleString('zh-CN');
        };
        
        const showUserManagement = async () => {
            userManagementVisible.value = true;
            await fetchUsers();
            await fetchRoles();
        };
        
        // 获取用户列表
        const fetchUsers = async () => {
            userLoading.value = true;
            try {
                const token = localStorage.getItem('access_token');
                const response = await axios.get('/api/users/', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                userList.value = response.data;
            } catch (error) {
                const message = error.response?.data?.error || '获取用户列表失败';
                ElMessage.error(message);
            } finally {
                userLoading.value = false;
            }
        };
        
        // 获取角色列表
        const fetchRoles = async () => {
            try {
                const token = localStorage.getItem('access_token');
                const response = await axios.get('/api/users/roles', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                roleList.value = response.data;
            } catch (error) {
                const message = error.response?.data?.error || '获取角色列表失败';
                ElMessage.error(message);
            }
        };
        
        // 显示新增用户对话框
        const showAddUserDialog = () => {
            isEditUser.value = false;
            userDialogVisible.value = true;
            resetUserForm();
        };
        
        // 重置用户表单
        const resetUserForm = () => {
            Object.assign(userForm, {
                id: null,
                username: '',
                email: '',
                password: '',
                role_id: null,
                is_active: true
            });
        };
        
        // 编辑用户
        const editUser = (user) => {
            isEditUser.value = true;
            userDialogVisible.value = true;
            Object.assign(userForm, {
                id: user.id,
                username: user.username,
                email: user.email,
                password: '',
                role_id: user.role_id,
                is_active: user.is_active
            });
        };
        
        // 提交用户信息
        const submitUser = async () => {
            if (!userForm.username || (!isEditUser.value && !userForm.password) || !userForm.role_id) {
                ElMessage.error('请填写必要信息');
                return;
            }
            
            userSubmitLoading.value = true;
            try {
                const token = localStorage.getItem('access_token');
                const config = {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                };
                
                const data = {
                    username: userForm.username,
                    email: userForm.email,
                    role_id: userForm.role_id,
                    is_active: userForm.is_active
                };
                
                // 如果有密码则添加
                if (userForm.password) {
                    data.password = userForm.password;
                }
                
                if (isEditUser.value) {
                    await axios.put(`/api/users/${userForm.id}`, data, config);
                    ElMessage.success('用户信息更新成功');
                } else {
                    await axios.post('/api/users/', data, config);
                    ElMessage.success('用户创建成功');
                }
                
                userDialogVisible.value = false;
                await fetchUsers();
            } catch (error) {
                const message = error.response?.data?.error || '操作失败';
                ElMessage.error(message);
            } finally {
                userSubmitLoading.value = false;
            }
        };
        
        // 切换用户状态
        const toggleUserStatus = async (user) => {
            try {
                const token = localStorage.getItem('access_token');
                await axios.put(`/api/users/${user.id}`, {
                    is_active: !user.is_active
                }, {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                ElMessage.success(`用户已${user.is_active ? '禁用' : '启用'}`);
                await fetchUsers();
            } catch (error) {
                const message = error.response?.data?.error || '操作失败';
                ElMessage.error(message);
            }
        };
        
        // 删除用户
        const deleteUser = (user) => {
            ElMessageBox.confirm(`确定要删除用户 ${user.username} 吗？`, '确认删除', {
                confirmButtonText: '确定',
                cancelButtonText: '取消',
                type: 'warning'
            }).then(async () => {
                try {
                    const token = localStorage.getItem('access_token');
                    await axios.delete(`/api/users/${user.id}`, {
                        headers: {
                            'Authorization': `Bearer ${token}`
                        }
                    });
                    ElMessage.success('用户删除成功');
                    await fetchUsers();
                } catch (error) {
                    const message = error.response?.data?.error || '删除失败';
                    ElMessage.error(message);
                }
            });
        };
        
        // 角色管理
        const showRoleManagement = () => {
            ElMessage.info('角色管理功能稍后开发');
        };
        
        // 页面加载时获取用户权限信息
        const fetchUserPermissions = async () => {
            try {
                const token = localStorage.getItem('access_token');
                const response = await axios.get('/api/auth/user', {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                
                // 更新用户信息（包含权限）
                const userInfo = response.data;
                localStorage.setItem('user_info', JSON.stringify(userInfo));
                currentUser.value = userInfo;
            } catch (error) {
                console.warn('获取用户权限失败:', error);
            }
        };
        
        onMounted(() => {
            fetchUserPermissions();
            fetchData();
        });
        
        return {
            tableData,
            loading,
            dialogVisible,
            isEdit,
            submitLoading,
            searchText,
            pagination,
            form,
            currentUser,
            fetchData,
            handleSearch,
            showAddDialog,
            showEditDialog,
            handleSubmit,
            handleDelete,
            exportExcel,
            exportPdf,
            handleLogout,
            formatDate,
            hasPermission,
            showUserManagement,
            // 用户管理相关
            userManagementVisible,
            userDialogVisible,
            isEditUser,
            userLoading,
            userSubmitLoading,
            userList,
            roleList,
            userForm,
            fetchUsers,
            fetchRoles,
            showAddUserDialog,
            editUser,
            submitUser,
            toggleUserStatus,
            deleteUser,
            showRoleManagement
        };
    }
};

// 路由配置
const routes = [
    { path: '/login', component: Login },
    { path: '/', component: DataManagement }
];

const router = createRouter({
    history: createWebHistory(),
    routes
});

// 路由守卫
router.beforeEach((to, from, next) => {
    const token = localStorage.getItem('access_token');
    
    if (to.path === '/login') {
        if (token) {
            next('/');
        } else {
            next();
        }
    } else {
        if (token) {
            next();
        } else {
            next('/login');
        }
    }
});

// 创建应用
const app = createApp({
    template: '<router-view></router-view>'
});

app.use(ElementPlus);
app.use(router);
app.mount('#app');