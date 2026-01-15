from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
# Create your models here.

class Release_Project(models.Model):
    """软件发行项目"""
    object = models.manager
    name = models.CharField(max_length=100, default='')
    order = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'

class Release_Model(models.Model):
    """软件发行型号"""
    objects = models.manager
    name = models.CharField(max_length=100, default='')
    create_time = models.DateTimeField(default=timezone.now)
    update_time = models.DateTimeField(auto_now=True)
    version_count = models.IntegerField(default=0)
    order = models.IntegerField(default=0)
    father = models.ForeignKey(Release_Project, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f'{self.name}'

class Release_Version(models.Model):
    """软件发行版本"""
    object = models.manager
    name = models.CharField(max_length=100)
    uuid = models.CharField(max_length=250)
    notes = models.CharField(max_length=300)
    create_time = models.DateTimeField(default=timezone.now)
    father = models.ForeignKey(Release_Model, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.father} / {self.name}'
    
class Release_File(models.Model):
    """软件发行文件"""
    object = models.manager
    release_version_id = models.IntegerField(default=0)
    name = models.CharField(max_length=100)
    uuid = models.CharField(max_length=100)
    create_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.name}'

class Test_Project(models.Model):
    """测试项目"""
    object = models.manager
    name = models.CharField(max_length=100)
    create_time = models.DateTimeField(default=timezone.now)
    show_case = models.BooleanField(default=True)
    show_bug = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name}'

class Test_Project_Version(models.Model):
    """测试项目版本"""
    object = models.manager
    father = models.ForeignKey(Test_Project, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    status = models.BooleanField(choices=((True, '启用'), (False, '终止')), default=True)
    create_time = models.DateTimeField(default=timezone.now)
    note = models.TextField(default='', max_length=10000)

    def __str__(self):
        return f'{self.name}'
        
class Test_Project_Structure_Node_H1(models.Model):
    """测试项目结构节点 1"""
    object = models.manager
    father = models.ForeignKey(Test_Project, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    number = models.IntegerField(default=0)
    bug_count = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'

class Test_Project_Structure_Node_H2(models.Model):
    """测试项目结构节点 2"""
    object = models.manager
    father = models.ForeignKey(Test_Project_Structure_Node_H1, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    number = models.IntegerField(default=0)
    bug_count = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'

class Test_Project_Structure_Node_H3(models.Model):
    """测试项目结构节点 3"""
    object = models.manager
    father = models.ForeignKey(Test_Project_Structure_Node_H2, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    number = models.IntegerField(default=0)
    bug_count = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'

class Test_Project_Structure_Node_H4(models.Model):
    """测试项目结构节点 4"""
    object = models.manager
    father = models.ForeignKey(Test_Project_Structure_Node_H3, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    number = models.IntegerField(default=0)
    bug_count = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'
    
class Test_Project_Structure_Node_H5(models.Model):
    """测试项目结构节点 5"""
    object = models.manager
    father = models.ForeignKey(Test_Project_Structure_Node_H4, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    number = models.IntegerField(default=0)
    bug_count = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name}'

class Bug_Status(models.Model):
    """缺陷状态"""
    object = models.manager
    name = models.CharField(max_length=100)
    status = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name}'

class Bug_Tag(models.Model):
    """缺陷标签"""
    object = models.manager
    name = models.CharField(max_length=100)
    status = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name}'

class Bug_Type(models.Model):
    """缺陷类型"""
    object = models.manager
    name = models.CharField(max_length=100)
    notes = models.CharField(max_length=100)
    status = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name}'

class Bug_Data(models.Model):
    """缺陷数据"""
    object = models.manager
    project = models.ForeignKey(Test_Project, on_delete=models.CASCADE, blank=True, null=True)
    project_version = models.ForeignKey(Test_Project_Version, on_delete=models.SET_NULL, blank=True, null=True)
    h1 = models.ForeignKey(Test_Project_Structure_Node_H1, on_delete=models.CASCADE, blank=True, null=True)
    h2 = models.ForeignKey(Test_Project_Structure_Node_H2, on_delete=models.CASCADE, blank=True, null=True)
    h3 = models.ForeignKey(Test_Project_Structure_Node_H3, on_delete=models.CASCADE, blank=True, null=True)
    h4 = models.ForeignKey(Test_Project_Structure_Node_H4, on_delete=models.CASCADE, blank=True, null=True)
    h5 = models.ForeignKey(Test_Project_Structure_Node_H5, on_delete=models.CASCADE, blank=True, null=True)
    name = models.CharField(max_length=200)
    tester = models.CharField(max_length=100)
    status = models.ForeignKey(Bug_Status, on_delete=models.SET_NULL, blank=True, null=True)
    tag = models.ManyToManyField(Bug_Tag, blank=True)
    type = models.ForeignKey(Bug_Type, on_delete=models.SET_NULL, blank=True, null=True)
    create_time = models.DateTimeField(default=timezone.now)
    update_time = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f'{self.name} / {self.h1} / {self.h2} / {self.h3} / {self.h4} / {self.h5}'

class Bug_Note(models.Model):
    """缺陷批注"""
    object = models.manager
    bug = models.ForeignKey(Bug_Data, on_delete=models.CASCADE)
    content = models.TextField(max_length=500)
    user = models.CharField(max_length=500)
    create_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.create_time

class Case_Data(models.Model):
    """用例数据"""
    object = models.manager
    order = models.IntegerField(default=0)
    project = models.ForeignKey(Test_Project, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, default='')
    creater = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    create_time = models.DateTimeField(auto_now=True)
    status = models.IntegerField(choices=((1, '待测'), (2, '通过'), (3, '失败'), (4, '阻塞'), (5, '废弃')), default=1)
    data = models.CharField(max_length=2000, default='', blank=True, null=True)

    def __str__(self):
        return self.name

class Test_Report(models.Model):
    """报告"""
    object = models.manager
    name = models.CharField(max_length=100, default='')
    uploader = models.CharField(max_length=100, default='')
    note = models.CharField(max_length=500, default='', blank=True, null=True)

    def __str__(self):
        return self.name

class Feedback_Rank(models.Model):
    object = models.manager
    name = models.CharField(max_length=500)
    status = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.rank}'
    
class Feedback(models.Model):
    object = models.manager
    project = models.ForeignKey(Test_Project, on_delete=models.SET_NULL, blank=True, null=True)
    department = models.CharField(max_length=100, default='None')
    user = models.CharField(max_length=100)
    content = models.TextField(max_length=500)
    rank = models.ForeignKey(Feedback_Rank, on_delete=models.SET_NULL, blank=True, null=True)
    version = models.ForeignKey(Test_Project_Version, on_delete=models.SET_NULL, blank=True, null=True)
    file = models.CharField(max_length=100, default='')
    create_time = models.DateTimeField(default=timezone.now)

class Feedback_Chat(models.Model):
    object = models.manager
    father = models.ForeignKey(Feedback, on_delete=models.CASCADE)
    content = models.TextField(max_length=500)
    department = models.CharField(max_length=100, default='None')
    user = models.CharField(max_length=100)
    create_time = models.DateTimeField(default=timezone.now)

class Feedback_File(models.Model):
    object = models.manager
    uuid = models.CharField(max_length=100)
    create_time = models.DateTimeField(default=timezone.now)

