# 基于FastAPI+Vue的毕业论文选题智能推荐系统的设计与实现

**项目编号** `A-011`  
**技术栈** Vue

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-011，基于FastAPI+Vue的毕业论文选题智能推荐系统的设计与实现」。具体材料以回复为准。

## 项目简介

本系统面向高校毕业设计选题场景，向学生、导师、管理员三类角色提供选题发布、智能推荐、画像分析、行为统计等闭环功能。前端使用 Vue3，后端使用 Python (FastAPI)，数据库使用 MySQL。

因此，开发一套集选题发布、智能推荐、行为分析与流程管理于一体的毕业论文选题智能推荐系统具有重要的现实意义。

#### 适用角色

- 新增角色（角色编码、角色名称、备注、分配菜单）。
- 为角色分配/修改菜单权限（树形菜单勾选）。
- **统计卡片**　用户总数、选题总数、申请总数、待审选题。
- **统计卡片**　我的选题数、审核中数、已通过数、被申请数。
- **统计卡片**　推荐选题数、收藏数、申请数、兴趣标签数。
- 新建/编辑/删除角色（内置角色 admin/teacher/student 不可删除）。
- 管理菜单树（含可见性控制 hidden 字段）。

#### 核心功能

**用户与权限管理**

- 注册（学生/导师，角色可选。管理员后台创建）、登录、登出、JWT 鉴权。
- **个人信息**　查看/修改基本信息、修改密码、上传头像（上传后右上角同步刷新）。
- **用户管理（管理员）**　增删改查、启停、重置密码、分配角色。
- **角色管理（管理员）**　增删改查、为角色分配菜单。
- **菜单管理（管理员）**　增删改查、菜单树。前端菜单按当前用户角色动态加载。
- **隐藏入口**　菜单管理菜单本身及"分配菜单"中"菜单管理"项在导航中隐藏。

**选题库动态管理**

- **导师**　发布选题（标题、方向、难度、关键词、描述、所需技能、上传封面图、可招人数）。
- **导师**　修改/撤销（仅在未通过审核或未被申请前）。
- **管理员**　审核（通过/驳回，附理由）、维护选题类别（CRUD）、维护关键词体系。
- **学生**　浏览选题（多条件搜索：类别/方向/难度/关键词/导师）。

**学生画像**

- **学生提交**　兴趣标签（多选）、历史课程成绩（课程+分数）、已读文献（标题+方向）。
- 系统根据学生选题行为（浏览、收藏、申请）动态调整画像权重。
- **画像可视化**　兴趣雷达、能力分布、关键词词云。

**智能选题推荐**

- **内容相似度**　基于关键词、方向 TF-IDF + 余弦相似度。
- **协同过滤**　基于"行为相似学生选过的选题"。
- 输出 Top-N 推荐列表，包含"推荐理由"文本说明（匹配的兴趣/关键词/相似学生）。

- **行为采集**　浏览、收藏、申请（含时间戳）。

**系统管理后台首页（一屏 5-7 图表）**

- **管理员首页**　用户数/选题数/申请数/审核待办（卡片）+ 6 图表（角色分布、选题状态分布、每日新增选题、热门关键词 Top10、行为漏斗、近30天活跃用户）。
- **导师首页**　我的选题数/审核中/已通过/被申请数（卡片）+ 5 图表（我的选题状态、申请趋势、申请来源方向、我的关键词词云、我选题的浏览/收藏 Top）。
- **学生首页**　推荐选题、我的收藏、我的申请、画像概览（卡片）+ 5 图表（兴趣雷达、关键词云、申请进度、最近浏览方向、推荐命中率）。

**全局要求**

列表分页（页码+总数+每页条数）。搜索区下拉框宽度统一（180px）。所有图片字段使用图片上传组件。

管理员可对用户进行增删改查、启用/禁用、重置密码（重置为 123456）、分配角色等操作。系统禁止删除超级管理员（uid=1）。

#### 系统设计

- **测试数据**　每张表 ≥ 15 条，创建时间分散于近 60 天内。

两者合并为最终用户关键词权重向量。

## 界面截图

[![演示视频 00:13](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/01.jpg)
[![演示视频 00:36](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/02.jpg)

[![演示视频 00:41](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/03.jpg)
[![演示视频 00:57](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/04.jpg)

[![演示视频 01:31](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/05.jpg)
[![演示视频 02:13](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/06.jpg)

[![演示视频 02:29](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/07.jpg)
[![用户登录界面截图](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/08.jpg)

[![用户注册界面截图](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/09.jpg)
[![智能推荐页面截图](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/5ad9983a76d435fe94f93edc072fbd6611e673f4/assets/project-details/a-011/10.jpg)

图片来自演示视频截帧、项目文档中的界面图。

### 演示视频

原项目包含演示视频。联系时发送「领取项目 A-011」，可一并询问对应视频。

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
