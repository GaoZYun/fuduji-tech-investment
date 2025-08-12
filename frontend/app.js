const { createApp } = Vue;
const { createRouter, createWebHistory } = VueRouter;

// Dashboard Component
const Dashboard = {
    template: `
        <div class="dashboard">
            <el-container>
                <el-header>
                    <h1>Project Data Management</h1>
                    <div class="header-actions">
                        <el-input v-model="search" placeholder="Search..." @input="fetchData" clearable style="width: 300px; margin-right: 10px;"></el-input>
                        <el-button type="primary" @click="dialogVisible = true">Add Data</el-button>
                        <el-button @click="exportExcel">Export Excel</el-button>
                        <el-button @click="exportPdf">Export PDF</el-button>
                        <el-button @click="handleLogout">Logout</el-button>
                    </div>
                </el-header>
                <el-main>
                    <el-table :data="tableData" style="width: 100%">
                        <el-table-column prop="id" label="ID" width="50"></el-table-column>
                        <el-table-column prop="brand" label="Brand"></el-table-column>
                        <el-table-column prop="agent" label="Agent"></el-table-column>
                        <el-table-column prop="farmer" label="Farmer"></el-table-column>
                        <el-table-column prop="phone_number" label="Phone"></el-table-column>
                        <el-table-column prop="address" label="Address"></el-table-column>
                        <el-table-column prop="salesperson" label="Salesperson"></el-table-column>
                        <el-table-column prop="survey_status" label="Survey Status"></el-table-column>
                        <el-table-column prop="component_count" label="Component Count"></el-table-column>
                        <el-table-column prop="notes" label="Notes"></el-table-column>
                        <el-table-column label="Actions">
                            <template #default="scope">
                                <el-button size="small" @click="handleEdit(scope.row)">Edit</el-button>
                                <el-button size="small" type="danger" @click="handleDelete(scope.row.id)">Delete</el-button>
                            </template>
                        </el-table-column>
                    </el-table>
                </el-main>
            </el-container>

            <el-dialog v-model="dialogVisible" :title="isEdit ? 'Edit Data' : 'Add Data'" width="500px">
                <el-form :model="form">
                    <el-form-item label="Brand"><el-input v-model="form.brand"></el-input></el-form-item>
                    <el-form-item label="Agent"><el-input v-model="form.agent"></el-input></el-form-item>
                    <el-form-item label="Farmer"><el-input v-model="form.farmer"></el-input></el-form-item>
                    <el-form-item label="Phone Number"><el-input v-model="form.phone_number"></el-input></el-form-item>
                    <el-form-item label="Address"><el-input v-model="form.address"></el-input></el-form-item>
                    <el-form-item label="Salesperson"><el-input v-model="form.salesperson"></el-input></el-form-item>
                    <el-form-item label="Survey Status"><el-input v-model="form.survey_status"></el-input></el-form-item>
                    <el-form-item label="Component Count"><el-input v-model.number="form.component_count"></el-input></el-form-item>
                    <el-form-item label="Notes"><el-input type="textarea" v-model="form.notes"></el-input></el-form-item>
                </el-form>
                <template #footer>
                    <el-button @click="dialogVisible = false">Cancel</el-button>
                    <el-button type="primary" @click="handleSubmit">Confirm</el-button>
                </template>
            </el-dialog>
        </div>
    `,
    data() {
        return {
            tableData: [],
            search: '',
            dialogVisible: false,
            isEdit: false,
            form: {
                id: null,
                brand: '',
                agent: '',
                farmer: '',
                phone_number: '',
                address: '',
                salesperson: '',
                survey_status: '',
                component_count: 0,
                notes: ''
            }
        };
    },
    methods: {
        async fetchData() {
            try {
                const response = await axios.get('/api/data', { params: { search: this.search } });
                this.tableData = response.data;
            } catch (error) {
                console.error(error);
                this.$message.error('Failed to fetch data.');
            }
        },
        handleEdit(row) {
            this.isEdit = true;
            this.form = { ...row };
            this.dialogVisible = true;
        },
        async handleDelete(id) {
            try {
                await axios.delete(`/api/data/${id}`);
                this.fetchData();
                this.$message.success('Data deleted successfully.');
            } catch (error) {
                console.error(error);
                this.$message.error('Failed to delete data.');
            }
        },
        async handleSubmit() {
            try {
                if (this.isEdit) {
                    await axios.put(`/api/data/${this.form.id}`, this.form);
                    this.$message.success('Data updated successfully.');
                } else {
                    await axios.post('/api/data', this.form);
                    this.$message.success('Data added successfully.');
                }
                this.dialogVisible = false;
                this.fetchData();
                this.resetForm();
            } catch (error) {
                console.error(error);
                this.$message.error('Failed to save data.');
            }
        },
        resetForm() {
            this.isEdit = false;
            this.form = { id: null, brand: '', agent: '', farmer: '', phone_number: '', address: '', salesperson: '', survey_status: '', component_count: 0, notes: '' };
        },
        handleLogout() {
            localStorage.removeItem('user');
            this.$router.push('/login');
        },
        async exportExcel() {
            try {
                const response = await axios.get('/api/export/excel', { responseType: 'blob' });
                const url = window.URL.createObjectURL(new Blob([response.data]));
                const link = document.createElement('a');
                link.href = url;
                link.setAttribute('download', 'project_data.xlsx');
                document.body.appendChild(link);
                link.click();
            } catch (error) {
                console.error(error);
                this.$message.error('Failed to export Excel.');
            }
        },
        async exportPdf() {
            try {
                const response = await axios.get('/api/export/pdf', { responseType: 'blob' });
                const url = window.URL.createObjectURL(new Blob([response.data]));
                const link = document.createElement('a');
                link.href = url;
                link.setAttribute('download', 'project_data.pdf');
                document.body.appendChild(link);
                link.click();
            } catch (error) {
                console.error(error);
                this.$message.error('Failed to export PDF.');
            }
        }
    },
    created() {
        this.fetchData();
    }
};

// Login Component
const Login = {
    template: `
        <el-card style="width: 400px; margin: 100px auto;">
            <h2>Login</h2>
            <el-form @submit.prevent="handleLogin">
                <el-form-item label="Username"><el-input v-model="username"></el-input></el-form-item>
                <el-form-item label="Password"><el-input type="password" v-model="password"></el-input></el-form-item>
                <el-form-item>
                    <el-button type="primary" @click="handleLogin">Login</el-button>
                </el-form-item>
            </el-form>
            <router-link to="/register">Don't have an account? Register</router-link>
        </el-card>
    `,
    data() {
        return { username: '', password: '' };
    },
    methods: {
        async handleLogin() {
            try {
                const response = await axios.post('/api/login', { username: this.username, password: this.password });
                localStorage.setItem('user', JSON.stringify(response.data));
                this.$router.push('/');
            } catch (error) {
                console.error(error);
                this.$message.error('Login failed.');
            }
        }
    }
};

// Register Component
const Register = {
    template: `
        <el-card style="width: 400px; margin: 100px auto;">
            <h2>Register</h2>
            <el-form @submit.prevent="handleRegister">
                <el-form-item label="Username"><el-input v-model="username"></el-input></el-form-item>
                <el-form-item label="Password"><el-input type="password" v-model="password"></el-input></el-form-item>
                <el-form-item>
                    <el-button type="primary" @click="handleRegister">Register</el-button>
                </el-form-item>
            </el-form>
            <router-link to="/login">Already have an account? Login</router-link>
        </el-card>
    `,
    data() {
        return { username: '', password: '' };
    },
    methods: {
        async handleRegister() {
            try {
                await axios.post('/api/register', { username: this.username, password: this.password });
                this.$router.push('/login');
            } catch (error) {
                console.error(error);
                this.$message.error('Registration failed.');
            }
        }
    }
};

// Router
const routes = [
    { path: '/login', component: Login },
    { path: '/register', component: Register },
    { path: '/', component: Dashboard, meta: { requiresAuth: true } }
];

const router = createRouter({
    history: createWebHistory(),
    routes
});

router.beforeEach((to, from, next) => {
    const loggedIn = localStorage.getItem('user');
    if (to.matched.some(record => record.meta.requiresAuth) && !loggedIn) {
        next('/login');
    } else {
        next();
    }
});

// App Initialization
const app = createApp({
    template: '<router-view></router-view>'
});

app.use(router);
app.use(ElementPlus);
app.mount('#app');
