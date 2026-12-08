import logging

from django.db.models import Q, Count
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST


from apps.students.services.guardians.guardian_detail_query_service import GuardianDetailQueryService
from apps.students.services.students.student_management import StudentService
from apps.students.forms.student_registration import StudentRegistrationForm
from apps.students.forms.guardian import GuardianRegistrationForm
from apps.students.services.students.student_registration import (
    StudentRegistrationService,
)
from apps.students.models import QuranLevel, Classroom, Guardian
from apps.students.choices import ProgramChoices
from apps.students.models.student import Status
from apps.students.services.students.student_query_service import StudentQueryService
from apps.students.models import Student
from apps.students.services.students.student_update_service import (
    StudentUpdateService,
)
from apps.students.forms.guardian_relationship import (
    GuardianRelationshipFormSet,
)

from apps.students.services.guardians.guardian_query_service import (
    GuardianQueryService,
)

from apps.students.forms.guardian_forms import GuardianUpdateForm
from apps.students.services.guardians.guardian_service import GuardianService

from apps.students.forms.classroom import ClassroomForm
from apps.students.services.classroom.classroom import ClassroomService


from apps.students.forms.quran_level import QuranLevelForm
from apps.students.services.quranlevel.quran_level import QuranLevelService


logger = logging.getLogger(__name__)


#############################  Student Management Views   ############################
############################   Student Management Views   ############################
############################   Student Management Views   ############################

@login_required
@permission_required("students.add_student", raise_exception=True)
def register_student(request):
    """
    Register a new student together with their guardian.

    Responsibilities:
    - Initialize and bind registration forms.
    - Validate student and guardian information.
    - Delegate registration to the service layer.
    - Handle registration errors.
    - Redirect after successful registration.
    """

    if request.method == "POST":

        # Bind both forms to submitted data and uploaded files.
        form = StudentRegistrationForm(
            request.POST,
            request.FILES,
        )

        guardian_form = GuardianRegistrationForm(
            request.POST,
            request.FILES,
            prefix="guardian",
        )

        # Validate both forms independently.
        student_is_valid = form.is_valid()
        guardian_is_valid = guardian_form.is_valid()

        if student_is_valid and guardian_is_valid:

            # Extract validated student information.
            student_data = form.cleaned_data.copy()

            # Separate relationship from guardian model fields.
            guardian_data = guardian_form.cleaned_data.copy()

            relationship = guardian_data.pop("relationship")

            # Prepare guardian information for the service.
            guardians_data = [
                {
                    "guardian_data": guardian_data,
                    "relationship": relationship,
                }
            ]

            try:

                # Delegate business logic to the service layer.
                student = StudentRegistrationService.create_student(
                    student_data=student_data,
                    guardians_data=guardians_data,
                    created_by=request.user,
                )

                messages.success(
                    request,
                    (
                        f"Student {student.first_name} "
                        f"successfully registered. "
                        f"Registration Number: "
                        f"{student.registration_number}"
                    ),
                )

                return redirect("students:student_list")

            except ValidationError as exc:

                # Display service-level validation errors.
                for error in exc.messages:
                    form.add_error(None, error)

            except IntegrityError:

                # The registration transaction has been rolled back.
                logger.exception(
                    "Database integrity error during student registration."
                )

                form.add_error(
                    None,
                    (
                        "Registration could not be completed because "
                        "of a database constraint. Please try again."
                    ),
                )

    else:

        # Initialize empty forms for GET requests.
        form = StudentRegistrationForm()
        guardian_form = GuardianRegistrationForm(prefix="guardian")

    context = {
        "form": form,
        "guardian_form": guardian_form,
        "page_title": "Register New Student",
        "page_title_key": "students",
    }

    return render(
        request,
        "students/register_student.html",
        context,
    )



@login_required
def student_list(request):
    filters = {
        "search": request.GET.get("search", "").strip(),
        "quran_level": request.GET.get("quran_level", "").strip(),
        "classroom": request.GET.get("classroom", "").strip(),
        "program": request.GET.get("program", "").strip(),
        "status": request.GET.get("status", "").strip(),
    }

    # Get filtered student records.
    student_queryset = StudentQueryService.get_student_list(**filters)

    # Display 5 students per page.
    paginator = Paginator(student_queryset, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Preserve active filters when navigating between pages.
    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "students": page_obj.object_list,
        "page_obj": page_obj,
        "student_counts": StudentQueryService.get_student_counts(),

        "quran_levels": QuranLevel.objects.filter(
            is_active=True
        ).order_by("order", "name"),

        "classrooms": Classroom.objects.filter(
            is_active=True
        ).order_by("name"),

        "program_choices": ProgramChoices.choices,
        "status_choices": Status.choices,
        "filters": filters,

        "querystring": query_params.urlencode(),

        "page_title": "Students",
        "page_title_key": "students",
    }

    return render(request, "students/student_list.html", context)


@login_required
def student_detail(request, pk):
    student = get_object_or_404(
        StudentQueryService.get_student_detail_queryset(),
        pk=pk,
    )

    context = {
        "student": student,
        "guardian_relationships": student.guardian_relationships.all(),
        "page_title": f"{student.first_name} {student.last_name}",
        "page_title_key": "students",
    }

    return render(
        request,
        "students/student_detail.html",
        context,
    )


@login_required
def student_edit(request, pk):
    student = get_object_or_404(
        Student.objects.select_related(
            "quran_level",
            "classroom",
        ),
        pk=pk,
    )

    if student.status != Status.ACTIVE:
        messages.error(
            request,
            "Archived students cannot be edited.",
        )
        return redirect(
            "students:student_detail",
            pk=student.pk,
        )

    guardian_queryset = Guardian.objects.order_by(
        "first_name",
        "last_name",
    )

    existing_relationships = (
        student.guardian_relationships
        .select_related("guardian")
        .order_by("id")
    )

    initial_guardians = [
        {
            "guardian": relationship.guardian_id,
            "relationship": relationship.relationship,
        }
        for relationship in existing_relationships
    ]

    if request.method == "POST":
        form = StudentRegistrationForm(
            data=request.POST,
            files=request.FILES,
            instance=student,
        )

        guardian_formset = GuardianRelationshipFormSet(
            request.POST,
            prefix="guardians",
            form_kwargs={
                "guardian_queryset": guardian_queryset,
            },
        )

        if form.is_valid() and guardian_formset.is_valid():
            guardians_data = []

            for guardian_form in guardian_formset.forms:
                data = guardian_form.cleaned_data

                if not data or data.get("DELETE"):
                    continue

                guardian = data.get("guardian")

                if guardian:
                    guardians_data.append({
                        "guardian_id": guardian.pk,
                        "relationship": data["relationship"],
                    })

            try:
                StudentUpdateService.update_student(
                    student=student,
                    student_data=form.cleaned_data,
                    updated_by=request.user,
                    guardians_data=guardians_data,
                )

                messages.success(
                    request,
                    "Student information and guardian relationships "
                    "updated successfully.",
                )

                return redirect(
                    "students:student_detail",
                    pk=student.pk,
                )

            except ValidationError as exc:
                for error in exc.messages:
                    messages.error(request, error)

    else:
        form = StudentRegistrationForm(instance=student)

        guardian_formset = GuardianRelationshipFormSet(
            initial=initial_guardians,
            prefix="guardians",
            form_kwargs={
                "guardian_queryset": guardian_queryset,
            },
        )

    context = {
        "form": form,
        "student": student,
        "guardian_formset": guardian_formset,
        "page_title": f"Edit {student.first_name} {student.last_name}",
        "page_title_key": "students",
    }

    return render(
        request,
        "students/student_edit.html",
        context,
    )



@login_required
@require_POST
def archive_student(request, pk):
    """Archive an active student."""

    student = get_object_or_404(Student, pk=pk)

    if student.status == Status.ARCHIVED:
        messages.warning(request, "This student is already archived.")
        return redirect("students:student_detail", pk=student.pk)

    reason = request.POST.get("archive_reason", "").strip()

    if not reason:
        messages.error(request, "Please provide an archive reason.")
        return redirect("students:student_detail", pk=student.pk)

    try:
        StudentService.archive_student(
            student_id=student.pk,
            reason=reason,
            archived_by=request.user,
        )

        messages.success(
            request,
            f"{student.first_name} {student.last_name} was archived successfully.",
        )

    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))

    return redirect("students:student_detail", pk=student.pk)


@login_required
@require_POST
def reactivate_student(request, pk):
    """Reactivate an archived student."""

    student = get_object_or_404(Student, pk=pk)

    if student.status == Status.ACTIVE:
        messages.warning(request, "This student is already active.")
        return redirect("students:student_detail", pk=student.pk)

    try:
        StudentRegistrationService.reactivate_student(
            student=student,
            updated_by=request.user,
        )

        messages.success(
            request,
            f"{student.first_name} {student.last_name} was reactivated successfully.",
        )

    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))

    return redirect("students:student_detail", pk=student.pk)




############################   Guardian Management Views   ############################
############################   Guardian Management Views   ############################
############################   Guardian Management Views   ############################


@login_required
@permission_required("students.add_guardian", raise_exception=True)
def register_guardian(request):
    pass



@login_required
def guardian_list(request):
    """
    Display guardians with search and pagination.
    """

    search = request.GET.get("search", "").strip()

    # Retrieve guardians using the query service.
    guardian_queryset = GuardianQueryService.get_guardian_list(
        search=search,
    )

    # Paginate guardian records.
    paginator = Paginator(guardian_queryset, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Preserve search parameters during pagination.
    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "guardians": page_obj.object_list,
        "page_obj": page_obj,

        "guardian_counts": (
            GuardianQueryService.get_guardian_counts()
        ),

        "filters": {
            "search": search,
        },

        "querystring": query_params.urlencode(),

        "page_title": "Guardians",
        "page_title_key": "guardians",
    }

    return render(
        request,
        "guardians/guardian_list.html",
        context,
    )



@login_required
def guardian_detail(request, pk):
    guardian = GuardianDetailQueryService.get_guardian_detail(
        guardian_id=pk
    )

    if guardian is None:
        raise Http404("Guardian not found.")

    context = {
        "guardian": guardian,
        "title": "Guardian Profile",
    }

    return render(request, "guardians/guardian_detail.html", context)


@login_required
def guardian_edit(request, pk):
    guardian = GuardianDetailQueryService.get_guardian_detail(
        guardian_id=pk
    )

    if guardian is None:
        raise Http404("Guardian not found.")

    if request.method == "POST":
        form = GuardianUpdateForm(
            request.POST,
            request.FILES,
            instance=guardian,
        )

        if form.is_valid():
            GuardianService.update_guardian(
                guardian,
                **form.cleaned_data,
            )

            messages.success(
                request,
                "Guardian information updated successfully.",
            )

            return redirect(
                "students:guardian_detail",
                pk=guardian.pk,
            )

    else:
        form = GuardianUpdateForm(instance=guardian)

    context = {
        "guardian": guardian,
        "form": form,
        "title": "Edit Guardian",
    }

    return render(request, "guardians/guardian_edit.html", context)




@login_required
def classroom_list(request):
    search_query = request.GET.get("q", "").strip()

    # Classroom summary statistics
    classroom_counts = Classroom.objects.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(is_active=True)),
        inactive=Count("id", filter=Q(is_active=False)),
    )

    # Classroom queryset with student counts
    classrooms = Classroom.objects.annotate(
        student_count=Count("students")
    ).order_by("name")

    if search_query:
        classrooms = classrooms.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query)
        )

    paginator = Paginator(classrooms, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "classrooms": page_obj,
        "page_obj": page_obj,
        "search_query": search_query,
        "classroom_counts": classroom_counts,
    }

    return render(
        request,
        "classrooms/classroom_list.html",
        context,
    )

@login_required
def classroom_create(request):
    if request.method == "POST":
        form = ClassroomForm(request.POST)

        if form.is_valid():
            try:
                ClassroomService.create_classroom(
                    classroom_data=form.cleaned_data
                )

                messages.success(
                    request,
                    "Classroom created successfully."
                )
                return redirect("students:classroom_list")

            except Exception:
                messages.error(
                    request,
                    "Unable to create classroom. Please try again."
                )
    else:
        form = ClassroomForm()

    return render(
        request,
        "classrooms/classroom_form.html",
        {"form": form, "title": "Create Classroom"},
    )


@login_required
def classroom_edit(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)

    if request.method == "POST":
        form = ClassroomForm(request.POST, instance=classroom)

        if form.is_valid():
            try:
                ClassroomService.update_classroom(
                    classroom=classroom,
                    classroom_data=form.cleaned_data,
                )

                messages.success(
                    request,
                    "Classroom updated successfully."
                )
                return redirect("students:classroom_list")

            except Exception:
                messages.error(
                    request,
                    "Unable to update classroom. Please try again."
                )
    else:
        form = ClassroomForm(instance=classroom)

    return render(
        request,
        "classrooms/classroom_form.html",
        {
            "form": form,
            "classroom": classroom,
            "title": "Edit Classroom",
        },
    )


@login_required
@require_POST
def classroom_deactivate(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)

    try:
        if classroom.is_active:
            ClassroomService.deactivate_classroom(
                classroom=classroom
            )
            messages.success(request, "Classroom deactivated successfully.")
        else:
            ClassroomService.activate_classroom(
                classroom=classroom
            )
            messages.success(request, "Classroom activated successfully.")

    except Exception:
        messages.error(
            request,
            "Unable to change classroom status. Please try again."
        )

    return redirect("students:classroom_list")


@login_required
@require_POST
def classroom_reactivate(request, pk):
    classroom = get_object_or_404(Classroom, pk=pk)

    ClassroomService.activate_classroom(classroom=classroom)

    messages.success(
        request,
        "Classroom activated successfully."
    )

    return redirect("students:classroom_list")











######################## Quran Level Management Views ########################
######################## Quran Level Management Views ########################
######################## Quran Level Management Views ########################
######################## Quran Level Management Views ########################


@login_required
def quran_level_list(request):

    search_query = request.GET.get("q", "").strip()

    level_counts = {
        "total": QuranLevel.objects.count(),
        "active": QuranLevel.objects.filter(is_active=True).count(),
        "inactive": QuranLevel.objects.filter(is_active=False).count(),
    }

    levels = QuranLevel.objects.all().order_by("order")

    if search_query:
        levels = levels.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    paginator = Paginator(levels, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "levels": page_obj,
        "page_obj": page_obj,
        "search_query": search_query,
        "level_counts": level_counts,
    }

    return render(
        request,
        "quranlevels/quran_level_list.html",
        context,
    )


@login_required
def quran_level_create(request):

    if request.method == "POST":
        form = QuranLevelForm(request.POST)

        if form.is_valid():
            try:
                QuranLevelService.create_quran_level(
                    level_data=form.cleaned_data
                )

                messages.success(
                    request,
                    "Quran level created successfully.",
                )

                return redirect("students:quran_level_list")

            except Exception:
                messages.error(
                    request,
                    "Unable to create Quran level. Please try again.",
                )

    else:
        form = QuranLevelForm()

    return render(
        request,
        "quranlevels/quran_level_form.html",
        {
            "form": form,
            "title": "Create Quran Level",
        },
    )


@login_required
def quran_level_edit(request, pk):

    level = get_object_or_404(QuranLevel, pk=pk)

    if request.method == "POST":
        form = QuranLevelForm(request.POST, instance=level)

        if form.is_valid():
            try:
                QuranLevelService.update_quran_level(
                    level=level,
                    level_data=form.cleaned_data,
                )

                messages.success(
                    request,
                    "Quran level updated successfully.",
                )

                return redirect("students:quran_level_list")

            except Exception:
                messages.error(
                    request,
                    "Unable to update Quran level. Please try again.",
                )

    else:
        form = QuranLevelForm(instance=level)

    return render(
        request,
        "quranlevels/quran_level_form.html",
        {
            "form": form,
            "level": level,
            "title": "Edit Quran Level",
        },
    )


@login_required
@require_POST
def quran_level_deactivate(request, pk):

    level = get_object_or_404(QuranLevel, pk=pk)

    QuranLevelService.deactivate_quran_level(level=level)

    messages.success(
        request,
        "Quran level deactivated successfully.",
    )

    return redirect("students:quran_level_list")


@login_required
@require_POST
def quran_level_activate(request, pk):

    level = get_object_or_404(QuranLevel, pk=pk)

    QuranLevelService.activate_quran_level(level=level)

    messages.success(
        request,
        "Quran level activated successfully.",
    )

    return redirect("students:quran_level_list")
