from django.http import JsonResponse, HttpResponse
from apps.entities.models import *



def health_check(request):
    return JsonResponse({"status": "ok"}, status=200)


def test(request):
    # e = Entities(name="e3", description="e3")
    # e.save()
    # d = Departments(name="d2", description="d2", entity_id=Entities.objects.get(id=1))
    # d.save()
    p = Projects(name="p1", description="p1", department_id=Departments.objects.get(id=2))
    p.save()
    # d = Departments.objects.get(name="d1")
    # p = Projects.objects.get(description="p3")
    # r = Departments.objects.get(entity_id=6)
    # return HttpResponse(r)

