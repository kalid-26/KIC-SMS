import logging


from django.shortcuts import get_object_or_404, render

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST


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
logger = logging.getLogger(__name__)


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











