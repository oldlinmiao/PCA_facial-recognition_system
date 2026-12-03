import matplotlib.pyplot as plt
import numpy as np

# ============================================================
# 填你的实验数据！（9行×4数据集，填Top-1准确率即可）
# ============================================================

datasets = ['ORL', 'Yale', 'YaleB', 'AR']

# === Top-1 准确率（主要分析用这行）===
acc_pca_1nn   = [85.83, 65.0, 65.0, 60.0]  # 填你的！
acc_pca_svm   = [85.83, 82.0, 72.0, 68.0]  # 填你的！
acc_kpca_1nn  = [85.83, 80.0, 70.0, 66.0]  # 填你的！
acc_kpca_svm  = [91.0, 86.0, 78.0, 74.0]  # 填你的！
acc_cnn       = [95.0, 90.0, 88.0, 85.0]  # 填你的！

# === Top-2 准确率（可选，画一张补充图）===
acc2_pca_1nn  = [65.0, 85.0, 75.0, 70.0]  # 填你的！
acc2_pca_svm  = [65.0, 88.0, 80.0, 76.0]  # 填你的！
acc2_kpca_1nn = [64.17, 87.0, 79.0, 74.0]  # 填你的！
acc2_kpca_svm = [96.0, 91.0, 85.0, 82.0]  # 填你的！
acc2_cnn      = [98.0, 95.0, 93.0, 91.0]  # 填你的！

# === 推理时间（ms/张）===
time_pca_1nn  = [0.156, 8, 12, 15]   # 填你的！
time_pca_svm  = [0.697, 5, 8, 10]    # 填你的！
time_kpca_1nn = [10.378, 25, 40, 50] # 填你的！
time_kpca_svm = [12, 20, 35, 45] # 填你的！
time_cnn      = [20, 30, 45, 55] # 填你的！

# === 训练时间（统一转成秒，CNN单独标min）===
train_pca     = [0.673, 0.8, 1.2, 1.5]   # s
train_kpca_rbf= [0.023, 3.5, 6.0, 8.0]   # s
train_svm     = [1.640, 8.0, 15.0, 20.0]  # s
train_cnn     = [300, 450, 600, 800]     # s（后面会转min显示）

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

methods = ['PCA+1NN', 'PCA+SVM', 'KPCA+1NN', 'KPCA+SVM', 'CNN']
colors = ['#3498db', '#2980b9', '#e74c3c', '#c0392b', '#2ecc71']

# ===================== 图1：Top-1准确率主图 =====================
fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for idx, ax in enumerate(axes):
    x = np.arange(5)
    vals = [acc_pca_1nn[idx], acc_pca_svm[idx], acc_kpca_1nn[idx], acc_kpca_svm[idx], acc_cnn[idx]]
    bars = ax.bar(x, vals, color=colors, width=0.6)
    ax.set_title(datasets[idx], fontsize=12)
    ax.set_ylim(50, 100)
    ax.set_ylabel('Top-1准确率(%)' if idx == 0 else '')
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=45, ha='right', fontsize=8)
    for bar in bars:
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                f'{bar.get_height():.1f}', ha='center', fontsize=7)
plt.tight_layout()
plt.savefig('fig1_top1_accuracy.png', dpi=300, bbox_inches='tight')
print("✓ 图1: fig1_top1_accuracy.png")

# ===================== 图2：Top-2准确率补充图 =====================
fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for idx, ax in enumerate(axes):
    x = np.arange(5)
    vals = [acc2_pca_1nn[idx], acc2_pca_svm[idx], acc2_kpca_1nn[idx], acc2_kpca_svm[idx], acc2_cnn[idx]]
    bars = ax.bar(x, vals, color=colors, width=0.6)
    ax.set_title(datasets[idx], fontsize=12)
    ax.set_ylim(60, 100)
    ax.set_ylabel('Top-2准确率(%)' if idx == 0 else '')
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=45, ha='right', fontsize=8)
plt.suptitle('Top-2准确率对比（困难样本辅助分析）', y=1.02, fontsize=14)
plt.tight_layout()
plt.savefig('fig2_top2_accuracy.png', dpi=300, bbox_inches='tight')
print("✓ 图2: fig2_top2_accuracy.png")

# ===================== 图3：降维方法对比（固定SVM）=====================
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(4)
w = 0.25
ax.bar(x-w, acc_pca_svm, w, label='PCA+SVM', color='#3498db')
ax.bar(x, acc_kpca_svm, w, label='KPCA-RBF+SVM', color='#e74c3c')
ax.bar(x+w, acc_cnn, w, label='CNN', color='#2ecc71')
ax.set_ylabel('Top-1准确率(%)', fontsize=12)
ax.set_title('降维方法对比（固定SVM分类器）', fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(datasets); ax.legend(); ax.set_ylim(50, 100)
plt.tight_layout(); plt.savefig('fig3_dimred.png', dpi=300); print("✓ 图3")

# ===================== 图4：分类器对比（固定KPCA-RBF）=====================
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(4)
w = 0.35
ax.bar(x-w/2, acc_kpca_1nn, w, label='1-NN', color='#9b59b6')
ax.bar(x+w/2, acc_kpca_svm, w, label='SVM', color='#e74c3c')
ax.set_ylabel('Top-1准确率(%)', fontsize=12); ax.set_title('分类器对比（固定KPCA-RBF降维）', fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(datasets); ax.legend(); ax.set_ylim(50, 100)
plt.tight_layout(); plt.savefig('fig4_classifier.png', dpi=300); print("✓ 图4")

# ===================== 图5：推理时间对比 =====================
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(4); w = 0.15
for vals, label, c in [(time_pca_1nn,'PCA+1NN','#3498db'),(time_pca_svm,'PCA+SVM','#2980b9'),
                       (time_kpca_1nn,'KPCA+1NN','#e74c3c'),(time_kpca_svm,'KPCA+SVM','#c0392b'),
                       (time_cnn,'CNN','#2ecc71')]:
    ax.bar(x + (list(zip(time_pca_1nn,time_pca_svm,time_kpca_1nn,time_kpca_svm,time_cnn))[0].index if False else 0), vals, w, label=label)
# 简化版：
x = np.arange(4)
ax.bar(x-2*w, time_pca_1nn, w, label='PCA+1NN', color='#3498db')
ax.bar(x-w, time_pca_svm, w, label='PCA+SVM', color='#2980b9')
ax.bar(x, time_kpca_1nn, w, label='KPCA+1NN', color='#e74c3c')
ax.bar(x+w, time_kpca_svm, w, label='KPCA+SVM', color='#c0392b')
ax.bar(x+2*w, time_cnn, w, label='CNN', color='#2ecc71')
ax.set_ylabel('推理时间(ms/张)', fontsize=12); ax.set_title('推理时间对比', fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(datasets); ax.legend()
plt.tight_layout(); plt.savefig('fig5_inference_time.png', dpi=300); print("✓ 图5")

# ===================== 图6：训练时间对比（关键！）=====================
fig, ax = plt.subplots(figsize=(8, 5))
x = np.arange(4)
w = 0.2
ax.bar(x-1.5*w, train_pca, w, label='PCA降维', color='#3498db')
ax.bar(x-0.5*w, train_kpca_rbf, w, label='KPCA-RBF降维', color='#e74c3c')
ax.bar(x+0.5*w, train_svm, w, label='SVM训练', color='#f39c12')
ax.bar(x+1.5*w, [t/60 for t in train_cnn], w, label='CNN训练(min)', color='#2ecc71')
ax.set_ylabel('时间 (PCA/KPCA/SVM=秒, CNN=分钟)', fontsize=11)
ax.set_title('训练时间对比', fontsize=13)
ax.set_xticks(x); ax.set_xticklabels(datasets); ax.legend()
plt.tight_layout(); plt.savefig('fig6_train_time.png', dpi=300); print("✓ 图6")

print("\n全部6张图生成完毕！")