import html

from helpers.branding_helper import get_branding


def mechanic_revision_html(payload: dict) -> str:
    """
    Builds the template for the mechanical revision finish email.
    """
    message_mapping = {
        "CREATION": "iniciado",
        "UPDATE": "retomado",
        "FINISH": "finalizado",
    }
    branding = get_branding(payload.get("system_name"))
    cc_url = f"{branding['cc_url_base']}/{payload['cc_id']}"

    body = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
        <meta charset="UTF-8">
        <title>Notificación de Peritaje Mecánico - {html.escape(branding["display_name"])}</title>
        </head>
        <body style="margin:0; padding:0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
        <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
            <td align="center" style="padding: 20px 0;">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
                <tr style="background-color: {branding["primary"]};">
                    <td style="padding: 20px; color: #ffffff; text-align: center;">
                    <h1 style="margin: 0; font-size: 24px;">{html.escape(branding["display_name"])}</h1>
                    <p style="margin: 5px 0 0; font-size: 16px;">{html.escape(str(payload["header"]))}</p>
                    </td>
                </tr>
                <tr>
                    <td style="padding: 30px;">
        <p style="font-size: 16px; color: #333333; margin: 0;">
        Estimado/a,
        </p>
        <p style="font-size: 16px; color: #333333; margin: 0 0 20px;">
        Se ha {message_mapping[payload["revision_status"]]} el peritaje mecánico del vehículo. A continuación los detalles:
        </p>
        <table width="100%" cellpadding="10" cellspacing="0" style="border-collapse: collapse; background-color: #f9f9f9; border: 1px solid #dddddd;">
        <tr>
        <td style="font-weight: bold; color: {branding["primary"]}; width: 40%;">Vehículo:</td>
        <td>{html.escape(str(payload["vehicle_display_name"]))}</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: {branding["primary"]};">Patente:</td>
        <td><strong>{html.escape(str(payload["license_plate"]))}</strong></td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: {branding["primary"]};">Kilometraje:</td>
        <td>{html.escape(str(payload["km"]))} km</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: {branding["primary"]};">Vendedor:</td>
        <td>{html.escape(str(payload["seller"]))}</td>
        </tr>
        </table>
        <div style="margin-top: 30px; text-align: center;">
            <p style="font-size: 16px; color: #333333; margin-bottom: 15px;">
            Puede acceder a los detalles del caso comercial haciendo clic en el siguiente botón:
            </p>
            <a href="{cc_url}" style="background-color: {branding["primary_2"]}; color: #ffffff; padding: 12px 25px; text-decoration: none; font-weight: bold; border-radius: 5px; display: inline-block;">
            Ver Caso Comercial
            </a>
        </div>
                    </td>
                </tr>
                <tr style="background-color: #eeeeee;">
                    <td style="padding: 20px; text-align: center; font-size: 12px; color: #777777;">
                    © 2026 {html.escape(branding["display_name"])} | Este es un mensaje automático, por favor no responda a este correo.
                    </td>
                </tr>
                </table>
            </td>
            </tr>
        </table>
        </body>
        </html>
    """
    return body
