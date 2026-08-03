from datetime import date, timedelta

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
)
from flask import request

from flask_login import (
    login_required,
    current_user,
)

from flask import send_file

from app.services.pdf_service import PDFService

from app.forms.report_forms import ReportForm

report_bp = Blueprint(
    "report",
    __name__,
)


@report_bp.route("/", methods=["GET", "POST"])
@login_required
def dashboard():

    form = ReportForm()

    if form.validate_on_submit():

        selected_month = int(form.month.data)

        start_date = form.start_date.data

        end_date = form.end_date.data

        current_year = date.today().year

        if (
            start_date.month != selected_month
            or end_date.month != selected_month
            or start_date.year != current_year
            or end_date.year != current_year
        ):

            flash(
                "Please select dates within the selected month.",
                "warning"
            )

            return redirect(
                url_for("report.dashboard")
            )

        if start_date > end_date:

            flash(
                "Start Date cannot be after End Date.",
                "warning"
            )

            return redirect(
                url_for("report.dashboard")
            )

        return redirect(

            url_for(

                "report.view_report",

                start=start_date.isoformat(),

                end=end_date.isoformat()

            )

        )

    return render_template(

        "reports/report_form.html",

        form=form

    )

from datetime import datetime

from app.services.report_service import ReportService


@report_bp.route("/view")
@login_required
def view_report():

    start_date = datetime.strptime(
        request.args.get("start"),
        "%Y-%m-%d",
    ).date()

    end_date = datetime.strptime(
        request.args.get("end"),
        "%Y-%m-%d",
    ).date()

    report = ReportService.generate(
        current_user.id,
        start_date,
        end_date,
    )

    return render_template(
        "reports/report.html",
        report=report,
        start_date=start_date,
        end_date=end_date,
        current_date=date.today(),
    )

@report_bp.route("/download")
@login_required
def download_pdf():

    start_date = datetime.strptime(
        request.args.get("start"),
        "%Y-%m-%d",
    ).date()

    end_date = datetime.strptime(
        request.args.get("end"),
        "%Y-%m-%d",
    ).date()

    report = ReportService.generate(
        current_user.id,
        start_date,
        end_date,
    )

    pdf = PDFService.generate(
        report,
        start_date,
        end_date,
    )

    filename = (
        f"Fynix_Report_"
        f"{start_date.strftime('%B_%Y')}.pdf"
    )

    return send_file(
        pdf,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf",
    )