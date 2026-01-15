from django.apps import AppConfig
from django.db.models.signals import post_migrate
from django.apps import apps

class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'main'

    def ready(self):
        post_migrate.connect(self.init_data, sender=self)
        return super().ready()
    
    def init_data(self, sender, **kwargs):  # noqa
        """预埋数据"""
        # 使用 apps 延迟加载模型，避免在初始化模型前加载
        Bug_Status = apps.get_model('main', 'Bug_Status')
        Bug_Type = apps.get_model('main', 'Bug_Type')
        Feedback_Rank = apps.get_model('main', 'Feedback_Rank')

        if not Bug_Status.objects.exists():
            import_data = ['建议', '警告', '严重', '已改', '不改', '仍有问题', '已改并关闭', '不改并关闭', '搁置']
            for each in import_data:
                Bug_Status.objects.create(name=each)

        if not Bug_Type.objects.exists():
            import_data = ['业务逻辑,需求理解错误或流程设计问题', '功能操作,功能无法使用或操作异常', '功能优化,功能存在但体验不佳', '界面优化,UI/UX问题', '性能优化,响应慢或资源占用高']
            for each in import_data:
                name, note = each.split(',')
                Bug_Type.objects.create(name=name, notes=note)

        if not Feedback_Rank.objects.exists():
            import_data = ['紧急', '一般', '建议', '处理中', '关闭']
            for each in import_data:
                Feedback_Rank.objects.create(name=each)
