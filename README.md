# My Test Platform —— 测试管理平台

@LiangMiangJian 2026-01-06

## 1.概述

## 2.实现功能

## 3.图例

## 4.项目配置

Python 版本建议 3.10，建议通过 Pycharm 创建 venv 虚拟环境进行开发。

**创建项目**

如果你想从零开始学习这个项目，则从这一步开始（仓库是创建好的项目）。

```shell
django-admin startproject TestPlatform
```

使用 `django-admin` 创建一个名为 TestPlatform 的项目。

这一步创建后，会在当前文件夹生成一个名为 TestPlatform 的项目文件夹，文件夹内包括：

- 一个和 TestPlatform 同名的文件夹，用来存储项目配置
- 一个 manage.py 文件，用来管理项目

进入 TestPlatform 项目文件夹，然后执行以下命令，创建应用。

```shell
python manage.py startapp main
```

使用 `manage.py` 创建一个名为 main 的网站应用，我们网页的相关代码都会放置在这里。

最终文件结构应当如下所示：

![image_0](images/image_0.png)

**初始化数据库**

```shell
python manage.py makemigrations main # 记录改动
python manage.py migrate # 创建表
python manage.py createsuperuser # 创建超级管理员
```

**运行**

```shell
python manage.py runserver
```

**配置**

```python
# 数据库初始化，手动填入以下内容
Bug_status = ['建议', '警告', '严重', '已改', '不改', '已改并关闭', '不改并关闭']
Bug_type = ['业务逻辑'， '功能操作', '功能优化', '界面优化']
Feedback_rank = ['紧急', '一般', '处理中', '关闭']
```

## 开源工具

Django，Echarts，Bootstrap，jQuery，jsMind, Python

## 拓展

- `models.py`：数据存放，实例化数据库里面的数据用于使用
- `admin.py`：models 注册
- `url.py`：路由文件，平台所有路由都在此
- `views.py`：页面文件，平台主要内容都在此
- `templates`：HTML 模板文件文件夹，包含所有 HTML 界面主体
- `settings.py`：配置文件，一些 django 系统功能在此配置
