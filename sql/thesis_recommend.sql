-- =============================================
-- 毕业论文选题智能推荐系统 数据库脚本
-- 数据库：thesis_recommend  字符集：utf8mb4
-- =============================================
DROP DATABASE IF EXISTS thesis_recommend;
CREATE DATABASE thesis_recommend DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE thesis_recommend;

-- -----------------------------
-- 1. 用户表
-- -----------------------------
CREATE TABLE sys_user (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE COMMENT '登录名',
  password VARCHAR(255) NOT NULL COMMENT 'bcrypt 密码',
  real_name VARCHAR(50) COMMENT '真实姓名',
  email VARCHAR(100) COMMENT '邮箱',
  phone VARCHAR(20) COMMENT '电话',
  gender TINYINT DEFAULT 0 COMMENT '0未知 1男 2女',
  avatar VARCHAR(255) COMMENT '头像 URL',
  status TINYINT DEFAULT 1 COMMENT '1启用 0禁用',
  remark VARCHAR(255) COMMENT '备注',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '系统用户';

-- -----------------------------
-- 2. 角色表
-- -----------------------------
CREATE TABLE sys_role (
  id INT AUTO_INCREMENT PRIMARY KEY,
  role_code VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
  role_name VARCHAR(50) NOT NULL COMMENT '角色名称',
  remark VARCHAR(255),
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '角色';

-- -----------------------------
-- 3. 菜单表
-- -----------------------------
CREATE TABLE sys_menu (
  id INT AUTO_INCREMENT PRIMARY KEY,
  parent_id INT DEFAULT 0 COMMENT '父菜单ID',
  menu_name VARCHAR(50) NOT NULL,
  menu_type TINYINT DEFAULT 1 COMMENT '1目录 2菜单 3按钮',
  path VARCHAR(200) COMMENT '前端路由',
  component VARCHAR(200) COMMENT '组件路径',
  icon VARCHAR(50),
  perms VARCHAR(100) COMMENT '权限标识',
  sort_no INT DEFAULT 0,
  hidden TINYINT DEFAULT 0 COMMENT '1隐藏 0显示',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '菜单';

-- -----------------------------
-- 4. 用户-角色 / 角色-菜单
-- -----------------------------
CREATE TABLE sys_user_role (
  user_id INT NOT NULL,
  role_id INT NOT NULL,
  PRIMARY KEY (user_id, role_id)
) COMMENT '用户角色关系';

CREATE TABLE sys_role_menu (
  role_id INT NOT NULL,
  menu_id INT NOT NULL,
  PRIMARY KEY (role_id, menu_id)
) COMMENT '角色菜单关系';

-- -----------------------------
-- 5. 选题相关
-- -----------------------------
CREATE TABLE topic_category (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL UNIQUE COMMENT '类别',
  description VARCHAR(255),
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '选题类别';

CREATE TABLE topic_keyword (
  id INT AUTO_INCREMENT PRIMARY KEY,
  word VARCHAR(50) NOT NULL UNIQUE COMMENT '关键词',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '关键词';

CREATE TABLE topic (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  category_id INT,
  teacher_id INT COMMENT '导师用户ID',
  direction VARCHAR(100) COMMENT '研究方向',
  difficulty TINYINT COMMENT '1易 2中 3难',
  description TEXT,
  required_skill VARCHAR(255),
  cover VARCHAR(255) COMMENT '封面图',
  quota INT DEFAULT 1 COMMENT '可招人数',
  status TINYINT DEFAULT 0 COMMENT '0待审 1通过 2驳回 3撤销',
  reject_reason VARCHAR(255),
  view_count INT DEFAULT 0,
  favorite_count INT DEFAULT 0,
  apply_count INT DEFAULT 0,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '选题';

CREATE TABLE topic_keyword_rel (
  topic_id INT NOT NULL,
  keyword_id INT NOT NULL,
  PRIMARY KEY (topic_id, keyword_id)
) COMMENT '选题-关键词';

-- -----------------------------
-- 6. 学生画像
-- -----------------------------
CREATE TABLE student_profile (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  student_no VARCHAR(50) COMMENT '学号',
  major VARCHAR(100) COMMENT '专业',
  grade VARCHAR(10) COMMENT '年级',
  bio VARCHAR(500) COMMENT '简介',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '学生画像';

CREATE TABLE student_interest (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  keyword_id INT NOT NULL,
  weight FLOAT DEFAULT 1.0,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '学生兴趣标签';

CREATE TABLE student_course (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  course_name VARCHAR(100) NOT NULL,
  score FLOAT,
  semester VARCHAR(20),
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '学生课程成绩';

CREATE TABLE student_literature (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  title VARCHAR(255) NOT NULL,
  direction VARCHAR(100),
  read_date DATE,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '已读文献';

-- -----------------------------
-- 7. 行为/收藏/申请/推荐日志
-- -----------------------------
CREATE TABLE behavior_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  topic_id INT NOT NULL,
  action VARCHAR(20) NOT NULL COMMENT 'view/favorite/apply',
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '行为日志';

CREATE TABLE favorite (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  topic_id INT NOT NULL,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uk_fav (user_id, topic_id)
) COMMENT '收藏';

CREATE TABLE application (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  topic_id INT NOT NULL,
  reason VARCHAR(500),
  status TINYINT DEFAULT 0 COMMENT '0待审 1通过 2拒绝',
  reply VARCHAR(500),
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '选题申请';

CREATE TABLE recommend_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  topic_id INT NOT NULL,
  score FLOAT,
  reason VARCHAR(500),
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT '推荐记录';

-- =============================================
-- 测试数据
-- 密码统一为 123456 的 bcrypt：$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG
-- =============================================
-- 角色
INSERT INTO sys_role(id,role_code,role_name,remark,create_time) VALUES
(1,'admin','管理员','系统管理员', DATE_SUB(NOW(),INTERVAL 60 DAY)),
(2,'teacher','导师','发布选题', DATE_SUB(NOW(),INTERVAL 59 DAY)),
(3,'student','学生','选题', DATE_SUB(NOW(),INTERVAL 58 DAY));

-- 菜单：parent_id=0 顶级
INSERT INTO sys_menu(id,parent_id,menu_name,menu_type,path,component,icon,perms,sort_no,hidden,create_time) VALUES
(1,0,'首页',2,'/dashboard','dashboard/Index','HomeFilled','dashboard:view',1,0,NOW()),
(2,0,'选题管理',1,'/topic',NULL,'Document',NULL,2,0,NOW()),
(3,2,'选题列表',2,'/topic/list','topic/List','List','topic:list',1,0,NOW()),
(4,2,'选题审核',2,'/topic/audit','topic/Audit','Check','topic:audit',2,0,NOW()),
(5,2,'类别管理',2,'/topic/category','topic/Category','Collection','topic:category',3,0,NOW()),
(6,2,'关键词管理',2,'/topic/keyword','topic/Keyword','PriceTag','topic:keyword',4,0,NOW()),
(7,0,'我的画像',2,'/profile/student','profile/Student','User','profile:student',3,0,NOW()),
(8,0,'智能推荐',2,'/recommend','recommend/Index','MagicStick','recommend:view',4,0,NOW()),
(9,0,'我的收藏',2,'/favorite','favorite/Index','Star','favorite:view',5,0,NOW()),
(10,0,'我的申请',2,'/application/mine','application/Mine','Tickets','application:mine',6,0,NOW()),
(11,0,'申请审核',2,'/application/audit','application/Audit','Promotion','application:audit',7,0,NOW()),
(12,0,'行为分析',2,'/behavior','behavior/Index','TrendCharts','behavior:view',8,0,NOW()),
(13,0,'系统管理',1,'/system',NULL,'Setting',NULL,9,0,NOW()),
(14,13,'用户管理',2,'/system/user','system/User','UserFilled','system:user',1,0,NOW()),
(15,13,'角色管理',2,'/system/role','system/Role','Avatar','system:role',2,0,NOW()),
(16,13,'菜单管理',2,'/system/menu','system/Menu','Menu','system:menu',3,1,NOW()),
(17,0,'个人中心',2,'/profile','profile/Index','User','profile:self',10,1,NOW());

-- 角色-菜单
-- 管理员：首页、选题管理(列表/审核/类别/关键词)、行为分析、系统管理、个人中心
INSERT INTO sys_role_menu(role_id, menu_id) VALUES
(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,12),(1,13),(1,14),(1,15),(1,16),(1,17);
-- 导师：首页、选题列表（发布/管理）、申请审核、行为分析、个人中心
INSERT INTO sys_role_menu(role_id, menu_id) VALUES
(2,1),(2,2),(2,3),(2,11),(2,12),(2,17);
-- 学生：首页、选题列表、我的画像、推荐、收藏、我的申请、个人中心（不含全局行为分析）
INSERT INTO sys_role_menu(role_id, menu_id) VALUES
(3,1),(3,2),(3,3),(3,7),(3,8),(3,9),(3,10),(3,17);

-- 用户（密码 = 123456）
INSERT INTO sys_user(id,username,password,real_name,email,phone,gender,status,create_time) VALUES
(1,'admin','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','超级管理员','admin@xx.com','13800000000',1,1, DATE_SUB(NOW(),INTERVAL 60 DAY)),
(2,'teacher01','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','王志强','wzq@xx.com','13800000001',1,1, DATE_SUB(NOW(),INTERVAL 55 DAY)),
(3,'teacher02','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','李文静','lwj@xx.com','13800000002',2,1, DATE_SUB(NOW(),INTERVAL 50 DAY)),
(4,'teacher03','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','张博','zb@xx.com','13800000003',1,1, DATE_SUB(NOW(),INTERVAL 48 DAY)),
(5,'teacher04','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','陈雨晴','cyq@xx.com','13800000004',2,1, DATE_SUB(NOW(),INTERVAL 45 DAY)),
(6,'student01','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','刘小明','lxm@xx.com','13900000001',1,1, DATE_SUB(NOW(),INTERVAL 40 DAY)),
(7,'student02','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','赵思琪','zsq@xx.com','13900000002',2,1, DATE_SUB(NOW(),INTERVAL 38 DAY)),
(8,'student03','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','孙浩','sh@xx.com','13900000003',1,1, DATE_SUB(NOW(),INTERVAL 35 DAY)),
(9,'student04','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','周婷','zt@xx.com','13900000004',2,1, DATE_SUB(NOW(),INTERVAL 33 DAY)),
(10,'student05','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','吴磊','wl@xx.com','13900000005',1,1, DATE_SUB(NOW(),INTERVAL 30 DAY)),
(11,'student06','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','郑佳','zj@xx.com','13900000006',2,1, DATE_SUB(NOW(),INTERVAL 28 DAY)),
(12,'student07','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','韩梅','hm@xx.com','13900000007',2,1, DATE_SUB(NOW(),INTERVAL 25 DAY)),
(13,'student08','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','谢俊','xj@xx.com','13900000008',1,1, DATE_SUB(NOW(),INTERVAL 22 DAY)),
(14,'student09','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','何琳','hl@xx.com','13900000009',2,1, DATE_SUB(NOW(),INTERVAL 20 DAY)),
(15,'student10','$2b$12$8sY7sQ2bX0qjFq2zV6mGyOiQbGCBl9xv3kSk2MJiC6Y2H1Q8m6ZuG','罗子豪','lzh@xx.com','13900000010',1,1, DATE_SUB(NOW(),INTERVAL 18 DAY));

-- 用户角色
INSERT INTO sys_user_role(user_id,role_id) VALUES
(1,1),(2,2),(3,2),(4,2),(5,2),
(6,3),(7,3),(8,3),(9,3),(10,3),(11,3),(12,3),(13,3),(14,3),(15,3);

-- 选题类别
INSERT INTO topic_category(id,name,description,create_time) VALUES
(1,'人工智能','机器学习/深度学习', DATE_SUB(NOW(),INTERVAL 55 DAY)),
(2,'大数据','数据采集/分析/可视化', DATE_SUB(NOW(),INTERVAL 54 DAY)),
(3,'物联网','嵌入式与传感器网络', DATE_SUB(NOW(),INTERVAL 53 DAY)),
(4,'Web开发','前后端Web系统', DATE_SUB(NOW(),INTERVAL 52 DAY)),
(5,'网络安全','安全攻防与防护', DATE_SUB(NOW(),INTERVAL 51 DAY)),
(6,'区块链','分布式账本应用', DATE_SUB(NOW(),INTERVAL 50 DAY)),
(7,'移动开发','Android/iOS', DATE_SUB(NOW(),INTERVAL 49 DAY)),
(8,'图形图像','计算机视觉与图形', DATE_SUB(NOW(),INTERVAL 48 DAY));

-- 关键词
INSERT INTO topic_keyword(id,word,create_time) VALUES
(1,'机器学习', DATE_SUB(NOW(),INTERVAL 55 DAY)),
(2,'深度学习', DATE_SUB(NOW(),INTERVAL 54 DAY)),
(3,'推荐系统', DATE_SUB(NOW(),INTERVAL 53 DAY)),
(4,'图像识别', DATE_SUB(NOW(),INTERVAL 52 DAY)),
(5,'自然语言处理', DATE_SUB(NOW(),INTERVAL 51 DAY)),
(6,'数据可视化', DATE_SUB(NOW(),INTERVAL 50 DAY)),
(7,'数据挖掘', DATE_SUB(NOW(),INTERVAL 49 DAY)),
(8,'Spark', DATE_SUB(NOW(),INTERVAL 48 DAY)),
(9,'Hadoop', DATE_SUB(NOW(),INTERVAL 47 DAY)),
(10,'Vue', DATE_SUB(NOW(),INTERVAL 46 DAY)),
(11,'React', DATE_SUB(NOW(),INTERVAL 45 DAY)),
(12,'SpringBoot', DATE_SUB(NOW(),INTERVAL 44 DAY)),
(13,'FastAPI', DATE_SUB(NOW(),INTERVAL 43 DAY)),
(14,'区块链', DATE_SUB(NOW(),INTERVAL 42 DAY)),
(15,'物联网', DATE_SUB(NOW(),INTERVAL 41 DAY)),
(16,'传感器', DATE_SUB(NOW(),INTERVAL 40 DAY)),
(17,'安全攻防', DATE_SUB(NOW(),INTERVAL 39 DAY)),
(18,'Android', DATE_SUB(NOW(),INTERVAL 38 DAY)),
(19,'iOS', DATE_SUB(NOW(),INTERVAL 37 DAY)),
(20,'OpenCV', DATE_SUB(NOW(),INTERVAL 36 DAY));

-- 选题
INSERT INTO topic(id,title,category_id,teacher_id,direction,difficulty,description,required_skill,quota,status,view_count,favorite_count,apply_count,create_time) VALUES
(1,'基于深度学习的人脸表情识别系统',1,2,'计算机视觉',3,'采用CNN对FER2013数据集进行训练并部署为Web服务','Python/PyTorch',2,1,120,18,5, DATE_SUB(NOW(),INTERVAL 45 DAY)),
(2,'基于协同过滤的电影推荐系统',1,2,'推荐系统',2,'结合用户行为构建协同过滤模型','Python',2,1,98,12,4, DATE_SUB(NOW(),INTERVAL 44 DAY)),
(3,'基于Vue3的在线教育平台',4,3,'Web全栈',2,'实现课程发布/学习/评价/直播','Vue/Node',3,1,150,22,6, DATE_SUB(NOW(),INTERVAL 42 DAY)),
(4,'基于Spark的电商日志分析平台',2,3,'大数据',3,'Spark+Kafka 实时分析','Scala/Spark',2,1,85,10,3, DATE_SUB(NOW(),INTERVAL 40 DAY)),
(5,'基于区块链的学历证书系统',6,4,'区块链',3,'Hyperledger Fabric 实现','Go/Fabric',1,1,60,7,2, DATE_SUB(NOW(),INTERVAL 38 DAY)),
(6,'智能家居物联网控制系统',3,4,'物联网',2,'ESP32+MQTT+小程序','C/MQTT',2,1,75,9,3, DATE_SUB(NOW(),INTERVAL 36 DAY)),
(7,'基于Transformer的中文情感分析',1,2,'NLP',3,'Bert中文情感分类','Python/HF',2,1,110,15,4, DATE_SUB(NOW(),INTERVAL 34 DAY)),
(8,'基于OpenCV的车牌识别系统',8,5,'图像识别',2,'车牌定位+字符分割+识别','Python/OpenCV',2,1,90,11,3, DATE_SUB(NOW(),INTERVAL 32 DAY)),
(9,'高校就业大数据分析平台',2,3,'数据可视化',2,'Pandas+Echarts','Python',2,1,70,8,2, DATE_SUB(NOW(),INTERVAL 30 DAY)),
(10,'基于Android的校园二手交易App',7,4,'移动开发',2,'Jetpack Compose','Kotlin',2,1,55,6,2, DATE_SUB(NOW(),INTERVAL 28 DAY)),
(11,'Web漏洞自动化扫描工具',5,5,'网络安全',3,'SQL注入/XSS自动检测','Python',1,1,40,4,1, DATE_SUB(NOW(),INTERVAL 26 DAY)),
(12,'校园智能问答机器人',1,2,'NLP',2,'基于RAG的问答','Python',2,1,65,7,2, DATE_SUB(NOW(),INTERVAL 24 DAY)),
(13,'基于React的项目管理系统',4,3,'Web全栈',2,'类Trello功能','React/Node',2,1,80,10,3, DATE_SUB(NOW(),INTERVAL 22 DAY)),
(14,'基于Hadoop的舆情分析平台',2,4,'大数据',3,'HDFS+Hive+Spark','Java',2,0,0,0,0, DATE_SUB(NOW(),INTERVAL 18 DAY)),
(15,'校园物联网考勤系统',3,5,'物联网',1,'RFID+WIFI','C',2,1,45,5,1, DATE_SUB(NOW(),INTERVAL 15 DAY)),
(16,'基于YOLO的口罩佩戴检测',8,2,'图像识别',2,'YOLOv8训练', 'Python',2,1,88,12,3, DATE_SUB(NOW(),INTERVAL 12 DAY)),
(17,'基于FastAPI的微服务订单系统',4,3,'后端架构',2,'FastAPI+Redis+MQ','Python',2,0,0,0,0, DATE_SUB(NOW(),INTERVAL 10 DAY)),
(18,'毕业论文选题推荐系统',1,4,'推荐系统',3,'融合算法实现','Python/Vue',2,1,200,30,8, DATE_SUB(NOW(),INTERVAL 8 DAY));

-- 选题-关键词
INSERT INTO topic_keyword_rel(topic_id, keyword_id) VALUES
(1,2),(1,4),(2,1),(2,3),(3,10),(3,12),(4,8),(4,7),(5,14),(6,15),(6,16),
(7,2),(7,5),(8,4),(8,20),(9,6),(9,7),(10,18),(11,17),(12,5),(12,3),
(13,11),(14,9),(14,7),(15,15),(16,2),(16,4),(17,13),(18,3),(18,1);

-- 学生画像
INSERT INTO student_profile(user_id,student_no,major,grade,bio,create_time) VALUES
(6,'2021001','计算机科学与技术','大四','热爱AI', DATE_SUB(NOW(),INTERVAL 40 DAY)),
(7,'2021002','软件工程','大四','喜欢前端', DATE_SUB(NOW(),INTERVAL 38 DAY)),
(8,'2021003','人工智能','大四','深度学习方向', DATE_SUB(NOW(),INTERVAL 35 DAY)),
(9,'2021004','大数据','大四','数据分析', DATE_SUB(NOW(),INTERVAL 33 DAY)),
(10,'2021005','计算机科学与技术','大四','后端开发', DATE_SUB(NOW(),INTERVAL 30 DAY)),
(11,'2021006','软件工程','大四','移动端', DATE_SUB(NOW(),INTERVAL 28 DAY)),
(12,'2021007','网络工程','大四','安全', DATE_SUB(NOW(),INTERVAL 25 DAY)),
(13,'2021008','物联网工程','大四','嵌入式', DATE_SUB(NOW(),INTERVAL 22 DAY)),
(14,'2021009','软件工程','大四','全栈', DATE_SUB(NOW(),INTERVAL 20 DAY)),
(15,'2021010','人工智能','大四','NLP', DATE_SUB(NOW(),INTERVAL 18 DAY));

-- 学生兴趣
INSERT INTO student_interest(user_id,keyword_id,weight,create_time) VALUES
(6,1,1.0,DATE_SUB(NOW(),INTERVAL 40 DAY)),(6,2,1.0,DATE_SUB(NOW(),INTERVAL 40 DAY)),(6,4,0.8,DATE_SUB(NOW(),INTERVAL 39 DAY)),
(7,10,1.0,DATE_SUB(NOW(),INTERVAL 38 DAY)),(7,11,0.8,DATE_SUB(NOW(),INTERVAL 38 DAY)),(7,12,0.7,DATE_SUB(NOW(),INTERVAL 37 DAY)),
(8,2,1.0,DATE_SUB(NOW(),INTERVAL 35 DAY)),(8,5,1.0,DATE_SUB(NOW(),INTERVAL 35 DAY)),(8,3,0.9,DATE_SUB(NOW(),INTERVAL 34 DAY)),
(9,6,1.0,DATE_SUB(NOW(),INTERVAL 33 DAY)),(9,7,1.0,DATE_SUB(NOW(),INTERVAL 33 DAY)),(9,8,0.8,DATE_SUB(NOW(),INTERVAL 32 DAY)),
(10,12,1.0,DATE_SUB(NOW(),INTERVAL 30 DAY)),(10,13,0.9,DATE_SUB(NOW(),INTERVAL 30 DAY)),
(11,18,1.0,DATE_SUB(NOW(),INTERVAL 28 DAY)),(11,19,0.7,DATE_SUB(NOW(),INTERVAL 28 DAY)),
(12,17,1.0,DATE_SUB(NOW(),INTERVAL 25 DAY)),
(13,15,1.0,DATE_SUB(NOW(),INTERVAL 22 DAY)),(13,16,0.9,DATE_SUB(NOW(),INTERVAL 22 DAY)),
(14,10,1.0,DATE_SUB(NOW(),INTERVAL 20 DAY)),(14,12,0.8,DATE_SUB(NOW(),INTERVAL 20 DAY)),
(15,5,1.0,DATE_SUB(NOW(),INTERVAL 18 DAY)),(15,3,0.9,DATE_SUB(NOW(),INTERVAL 18 DAY));

-- 课程
INSERT INTO student_course(user_id,course_name,score,semester,create_time) VALUES
(6,'机器学习',92,'2024春',DATE_SUB(NOW(),INTERVAL 50 DAY)),
(6,'深度学习',88,'2024秋',DATE_SUB(NOW(),INTERVAL 40 DAY)),
(7,'Web开发',90,'2024春',DATE_SUB(NOW(),INTERVAL 48 DAY)),
(7,'数据库',85,'2024秋',DATE_SUB(NOW(),INTERVAL 38 DAY)),
(8,'NLP',93,'2024春',DATE_SUB(NOW(),INTERVAL 45 DAY)),
(9,'数据挖掘',89,'2024春',DATE_SUB(NOW(),INTERVAL 43 DAY)),
(10,'软件架构',86,'2024秋',DATE_SUB(NOW(),INTERVAL 36 DAY)),
(11,'移动开发',88,'2024春',DATE_SUB(NOW(),INTERVAL 32 DAY)),
(12,'网络安全',91,'2024春',DATE_SUB(NOW(),INTERVAL 30 DAY)),
(13,'嵌入式',87,'2024春',DATE_SUB(NOW(),INTERVAL 28 DAY)),
(14,'前端工程化',92,'2024秋',DATE_SUB(NOW(),INTERVAL 24 DAY)),
(15,'计算机视觉',95,'2024秋',DATE_SUB(NOW(),INTERVAL 22 DAY)),
(6,'数据结构',86,'2023秋',DATE_SUB(NOW(),INTERVAL 55 DAY)),
(7,'操作系统',83,'2023秋',DATE_SUB(NOW(),INTERVAL 52 DAY)),
(8,'算法分析',90,'2024春',DATE_SUB(NOW(),INTERVAL 47 DAY));

-- 已读文献
INSERT INTO student_literature(user_id,title,direction,read_date,create_time) VALUES
(6,'Attention Is All You Need','深度学习','2025-02-10',DATE_SUB(NOW(),INTERVAL 50 DAY)),
(6,'ResNet 论文','深度学习','2025-03-12',DATE_SUB(NOW(),INTERVAL 40 DAY)),
(7,'Vue3 原理与实践','Web开发','2025-03-05',DATE_SUB(NOW(),INTERVAL 38 DAY)),
(8,'BERT 论文','NLP','2025-02-20',DATE_SUB(NOW(),INTERVAL 45 DAY)),
(9,'Spark 论文','大数据','2025-03-01',DATE_SUB(NOW(),INTERVAL 43 DAY)),
(10,'微服务架构设计','后端','2025-03-20',DATE_SUB(NOW(),INTERVAL 36 DAY)),
(11,'Compose 实战','移动','2025-04-01',DATE_SUB(NOW(),INTERVAL 32 DAY)),
(12,'Web 安全深度剖析','安全','2025-04-05',DATE_SUB(NOW(),INTERVAL 30 DAY)),
(13,'物联网架构','IoT','2025-04-10',DATE_SUB(NOW(),INTERVAL 28 DAY)),
(14,'前端工程化','前端','2025-04-15',DATE_SUB(NOW(),INTERVAL 24 DAY)),
(15,'YOLO 系列','CV','2025-04-20',DATE_SUB(NOW(),INTERVAL 22 DAY)),
(6,'GPT-4 技术报告','深度学习','2025-04-25',DATE_SUB(NOW(),INTERVAL 18 DAY)),
(7,'CSS 揭秘','前端','2025-04-28',DATE_SUB(NOW(),INTERVAL 15 DAY)),
(8,'GraphRAG','NLP','2025-05-01',DATE_SUB(NOW(),INTERVAL 10 DAY)),
(9,'Pandas 实战','数据','2025-05-05',DATE_SUB(NOW(),INTERVAL 8 DAY));

-- 行为日志
INSERT INTO behavior_log(user_id,topic_id,action,create_time) VALUES
(6,1,'view',DATE_SUB(NOW(),INTERVAL 40 DAY)),(6,1,'favorite',DATE_SUB(NOW(),INTERVAL 39 DAY)),(6,1,'apply',DATE_SUB(NOW(),INTERVAL 38 DAY)),
(6,2,'view',DATE_SUB(NOW(),INTERVAL 35 DAY)),(6,2,'favorite',DATE_SUB(NOW(),INTERVAL 34 DAY)),
(7,3,'view',DATE_SUB(NOW(),INTERVAL 36 DAY)),(7,3,'favorite',DATE_SUB(NOW(),INTERVAL 35 DAY)),(7,3,'apply',DATE_SUB(NOW(),INTERVAL 34 DAY)),
(8,7,'view',DATE_SUB(NOW(),INTERVAL 30 DAY)),(8,7,'favorite',DATE_SUB(NOW(),INTERVAL 29 DAY)),(8,7,'apply',DATE_SUB(NOW(),INTERVAL 28 DAY)),
(9,9,'view',DATE_SUB(NOW(),INTERVAL 25 DAY)),(9,9,'favorite',DATE_SUB(NOW(),INTERVAL 24 DAY)),
(10,3,'view',DATE_SUB(NOW(),INTERVAL 22 DAY)),(10,13,'view',DATE_SUB(NOW(),INTERVAL 21 DAY)),(10,13,'apply',DATE_SUB(NOW(),INTERVAL 20 DAY)),
(11,10,'view',DATE_SUB(NOW(),INTERVAL 18 DAY)),(11,10,'favorite',DATE_SUB(NOW(),INTERVAL 17 DAY)),
(12,11,'view',DATE_SUB(NOW(),INTERVAL 15 DAY)),(12,11,'apply',DATE_SUB(NOW(),INTERVAL 14 DAY)),
(13,6,'view',DATE_SUB(NOW(),INTERVAL 12 DAY)),(13,6,'favorite',DATE_SUB(NOW(),INTERVAL 11 DAY)),(13,15,'view',DATE_SUB(NOW(),INTERVAL 10 DAY)),
(14,3,'view',DATE_SUB(NOW(),INTERVAL 8 DAY)),(14,13,'favorite',DATE_SUB(NOW(),INTERVAL 7 DAY)),
(15,7,'view',DATE_SUB(NOW(),INTERVAL 6 DAY)),(15,16,'view',DATE_SUB(NOW(),INTERVAL 5 DAY)),(15,16,'apply',DATE_SUB(NOW(),INTERVAL 4 DAY)),
(6,18,'view',DATE_SUB(NOW(),INTERVAL 3 DAY)),(7,18,'view',DATE_SUB(NOW(),INTERVAL 2 DAY)),(8,18,'view',DATE_SUB(NOW(),INTERVAL 1 DAY));

-- 收藏
INSERT INTO favorite(user_id,topic_id,create_time) VALUES
(6,1,DATE_SUB(NOW(),INTERVAL 39 DAY)),(6,2,DATE_SUB(NOW(),INTERVAL 34 DAY)),
(7,3,DATE_SUB(NOW(),INTERVAL 35 DAY)),(7,13,DATE_SUB(NOW(),INTERVAL 22 DAY)),
(8,7,DATE_SUB(NOW(),INTERVAL 29 DAY)),(8,12,DATE_SUB(NOW(),INTERVAL 20 DAY)),
(9,9,DATE_SUB(NOW(),INTERVAL 24 DAY)),(9,4,DATE_SUB(NOW(),INTERVAL 18 DAY)),
(10,3,DATE_SUB(NOW(),INTERVAL 22 DAY)),(11,10,DATE_SUB(NOW(),INTERVAL 17 DAY)),
(12,11,DATE_SUB(NOW(),INTERVAL 14 DAY)),(13,6,DATE_SUB(NOW(),INTERVAL 11 DAY)),
(14,13,DATE_SUB(NOW(),INTERVAL 7 DAY)),(15,7,DATE_SUB(NOW(),INTERVAL 5 DAY)),
(15,16,DATE_SUB(NOW(),INTERVAL 4 DAY));

-- 申请
INSERT INTO application(user_id,topic_id,reason,status,reply,create_time) VALUES
(6,1,'我对人脸识别非常感兴趣，已学习PyTorch',1,'欢迎加入',DATE_SUB(NOW(),INTERVAL 38 DAY)),
(7,3,'熟悉Vue3和Element-Plus',1,'通过',DATE_SUB(NOW(),INTERVAL 34 DAY)),
(8,7,'有NLP课程基础',0,NULL,DATE_SUB(NOW(),INTERVAL 28 DAY)),
(9,9,'数据可视化能力强',2,'名额已满',DATE_SUB(NOW(),INTERVAL 23 DAY)),
(10,13,'熟悉React',1,'通过',DATE_SUB(NOW(),INTERVAL 20 DAY)),
(11,10,'Android 开发两年',0,NULL,DATE_SUB(NOW(),INTERVAL 16 DAY)),
(12,11,'安全竞赛获奖',1,'通过',DATE_SUB(NOW(),INTERVAL 14 DAY)),
(13,6,'熟悉ESP32',0,NULL,DATE_SUB(NOW(),INTERVAL 11 DAY)),
(14,13,'前端项目经验',0,NULL,DATE_SUB(NOW(),INTERVAL 7 DAY)),
(15,16,'YOLO 实战过',0,NULL,DATE_SUB(NOW(),INTERVAL 4 DAY)),
(6,18,'希望参与算法实现',0,NULL,DATE_SUB(NOW(),INTERVAL 2 DAY)),
(7,18,'感兴趣',0,NULL,DATE_SUB(NOW(),INTERVAL 1 DAY)),
(8,2,'熟悉协同过滤',1,'欢迎',DATE_SUB(NOW(),INTERVAL 25 DAY)),
(10,4,'Spark 学习中',2,'要求过高',DATE_SUB(NOW(),INTERVAL 18 DAY)),
(11,15,'IoT基础好',1,'通过',DATE_SUB(NOW(),INTERVAL 9 DAY));

-- 推荐记录（部分示例）
INSERT INTO recommend_log(user_id,topic_id,score,reason,create_time) VALUES
(6,1,0.92,'匹配关键词：深度学习/图像识别',DATE_SUB(NOW(),INTERVAL 30 DAY)),
(6,16,0.85,'匹配关键词：深度学习/图像识别',DATE_SUB(NOW(),INTERVAL 12 DAY)),
(7,3,0.90,'匹配关键词：Vue',DATE_SUB(NOW(),INTERVAL 28 DAY)),
(7,13,0.83,'匹配关键词：React',DATE_SUB(NOW(),INTERVAL 22 DAY)),
(8,7,0.91,'匹配关键词：NLP/Transformer',DATE_SUB(NOW(),INTERVAL 25 DAY)),
(8,12,0.84,'匹配关键词：NLP/推荐',DATE_SUB(NOW(),INTERVAL 20 DAY)),
(9,4,0.88,'匹配关键词：Spark/数据',DATE_SUB(NOW(),INTERVAL 22 DAY)),
(9,9,0.85,'匹配关键词：可视化',DATE_SUB(NOW(),INTERVAL 18 DAY)),
(10,17,0.86,'匹配关键词：FastAPI/后端',DATE_SUB(NOW(),INTERVAL 10 DAY)),
(11,10,0.89,'匹配关键词：Android',DATE_SUB(NOW(),INTERVAL 16 DAY)),
(12,11,0.92,'匹配关键词：安全',DATE_SUB(NOW(),INTERVAL 14 DAY)),
(13,6,0.91,'匹配关键词：物联网',DATE_SUB(NOW(),INTERVAL 11 DAY)),
(13,15,0.87,'匹配关键词：物联网/传感器',DATE_SUB(NOW(),INTERVAL 9 DAY)),
(14,3,0.88,'匹配关键词：Vue/前端',DATE_SUB(NOW(),INTERVAL 8 DAY)),
(15,7,0.93,'匹配关键词：NLP',DATE_SUB(NOW(),INTERVAL 6 DAY));
