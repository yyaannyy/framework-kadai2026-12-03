from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import EquipmentForm, CategoryForm
from .models import Equipment, Loan, Category


# 一覧（ログイン不要）
def equipment_list(request):
    category_id = request.GET.get("category")
    items = Equipment.objects.select_related("category")
    if category_id:
        items = items.filter(category_id=category_id)

    categories = Category.objects.all()
    today = timezone.localdate()
    
    return render(request, "equipment/list.html", {"items": items, "categories": categories, "today": today, "request": request})


def equipment_history(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    loans = item.loans.all()
    return render(request, "equipment/history.html", {"item": item, "loans": loans})

# 登録
@login_required
def equipment_create(request):
    if request.method == "POST":
        form = EquipmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm()
    return render(request, "equipment/form.html", {"form": form})


# 編集（instance=item が「更新」の目印）
@login_required
def equipment_update(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        form = EquipmentForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm(instance=item)
    return render(request, "equipment/form.html", {"form": form})


# 削除（GET は確認画面、POST で削除）
@login_required
def equipment_delete(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        item.delete()
        return redirect("equipment:list")
    return render(request, "equipment/confirm_delete.html", {"item": item})


# 貸出（POST のときだけ状態を書き換える）
@login_required
def equipment_lend(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST" and item.status == "available":
        Loan.objects.create(
            equipment=item,
            borrower=request.user,
            due_date=timezone.localdate() + timedelta(days=7),
        )
        item.status = "lent"
        item.save()
    return redirect("equipment:list")


# 返却
@login_required
def equipment_return(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        loan = item.current_loan
        if loan:
            loan.returned_at = timezone.now()
            loan.save()

        item.status = "available"
        item.save()
    return redirect("equipment:list")

@login_required
def my_loans(request):
    loans = Loan.objects.filter(borrower=request.user).select_related("equipment")
    return render(request, "equipment/my_loans.html",{"loans":loans})


@login_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = CategoryForm()

    return render(request, "equipment/category_form.html", {"form": form})
