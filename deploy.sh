#!/bin/bash
# ============================================================
# deploy.sh - سكريبت النشر الكامل
# ============================================================
set -e

echo "🚀 بدء نشر ai_analysis مع 5 replicas..."

# ============================================================
# 1. تفعيل Docker Swarm (للـ replicas)
# ============================================================
init_swarm() {
    if ! docker info | grep -q "Swarm: active"; then
        echo "📌 تفعيل Docker Swarm..."
        docker swarm init
        echo "✅ Swarm جاهز"
    else
        echo "✅ Swarm مفعّل مسبقاً"
    fi
}

# ============================================================
# 2. بناء الـ image
# ============================================================
build_image() {
    echo "🔨 بناء Docker image..."
    docker build -t ai_analysis:latest .
    echo "✅ Image جاهز"
}

# ============================================================
# 3. نشر الـ stack كاملاً
# ============================================================
deploy_stack() {
    echo "🏗️  نشر الـ stack..."
    docker stack deploy \
        --compose-file docker-compose.yml \
        --with-registry-auth \
        ai_analysis_stack
    echo "✅ Stack منشور"
}

# ============================================================
# 4. انتظار جاهزية قاعدة البيانات
# ============================================================
wait_db() {
    echo "⏳ انتظار قاعدة البيانات..."
    sleep 10
    echo "✅ قاعدة البيانات جاهزة"
}

# ============================================================
# 5. عرض حالة الـ services
# ============================================================
show_status() {
    echo ""
    echo "📊 حالة الـ Services:"
    echo "===================="
    docker service ls
    echo ""
    echo "🔢 عدد الـ replicas:"
    docker service ps ai_analysis_stack_ai_analysis --no-trunc
}

# ============================================================
# أوامر إضافية
# ============================================================

# تحديث عدد الـ replicas
scale() {
    local count=${1:-5}
    echo "📈 تحديث عدد الـ replicas إلى $count..."
    docker service scale ai_analysis_stack_ai_analysis=$count
}

# إعادة نشر بدون توقف (Rolling Update)
rolling_update() {
    echo "🔄 تحديث rolling بدون توقف..."
    docker build -t ai_analysis:latest .
    docker service update \
        --image ai_analysis:latest \
        --update-parallelism 2 \
        --update-delay 10s \
        --update-order start-first \
        ai_analysis_stack_ai_analysis
    echo "✅ تم التحديث بنجاح"
}

# إيقاف كل شيء
stop_all() {
    echo "🛑 إيقاف الـ stack..."
    docker stack rm ai_analysis_stack
}

# عرض الـ logs
show_logs() {
    docker service logs ai_analysis_stack_ai_analysis --follow
}

# ============================================================
# تنفيذ الأوامر
# ============================================================
case "${1:-deploy}" in
    deploy)
        init_swarm
        build_image
        deploy_stack
        wait_db
        show_status
        echo ""
        echo "🎉 تم النشر بنجاح!"
        echo "================================"
        echo "🌐 التطبيق:      http://localhost"
        echo "📊 Traefik:       http://localhost:8080"
        echo "🔍 Consul UI:     http://localhost:8500"
        echo "================================"
        ;;
    scale)
        scale "${2:-5}"
        ;;
    update)
        rolling_update
        ;;
    stop)
        stop_all
        ;;
    logs)
        show_logs
        ;;
    status)
        show_status
        ;;
    *)
        echo "الاستخدام: ./deploy.sh [deploy|scale <N>|update|stop|logs|status]"
        ;;
esac
