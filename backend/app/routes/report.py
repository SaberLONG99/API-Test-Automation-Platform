import os

from flask import Blueprint, send_from_directory

report_bp = Blueprint("report", __name__)


@report_bp.route("/get-report/<path:filename>", methods=["GET"])
def get_report_file(filename):
    """
    获取Allure报告文件

    :param filename:
    :return:
    """
    base_dir = os.getcwd()
    report_dir = os.path.join(base_dir, "reports")
    return send_from_directory(report_dir, filename)
