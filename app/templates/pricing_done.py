import html


def pricing_done_html(payload: dict) -> str:
    body = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
        <meta charset="UTF-8">
        <title>Notificación del Sistema Example</title>
        </head>
        <body style="margin:0; padding:0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
        <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
            <td align="center" style="padding: 20px 0;">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
                <!-- Encabezado -->
                <tr style="background-color: #005073;">
                    <td style="padding: 20px; color: #ffffff; text-align: center;">
                    <h1 style="margin: 0; font-size: 24px;">ExampleApp</h1>
                    <p style="margin: 5px 0 0; font-size: 16px;">Notificación automática</p>
                    </td>
                </tr>
                <!-- Cuerpo del mensaje -->
                <tr>
                    <td style="padding: 30px;">
        <p style="font-size: 16px; color: #333333; margin: 0;">
        Estimado usuario,
        </p>
        <p style="font-size: 16px; color: #333333; margin: 0 0 20px;">
        Le informamos que se ha generado un nuevo evento en el sistema.
        </p>
        <table width="100%" cellpadding="10" cellspacing="0" style="border-collapse: collapse; background-color: #f9f9f9; border: 1px solid #dddddd;">
        <tr>
        <td style="font-weight: bold; color: #005073; width: 30%;">Evento:</td>
        <td>Pricing finalizado</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #005073;">Usuario:</td>
        <td>{html.escape(str(payload["user_name"]))}</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #005073;">Fecha y hora:</td>
        <td>{str(payload["finish_date"])}</td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #005073;">Patente:</td>
        <td><strong>{html.escape(str(payload["license_plate"]))}</strong></td>
        </tr>
        <tr>
        <td style="font-weight: bold; color: #005073;">Detalles:</td>
        <td>Se ha completado la oferta final del vehículo..</td>
        </tr>
        </table>
        <p style="font-size: 16px; color: #333333; margin: 20px 0 0;">
        Para más detalles, ingrese al sistema desde
        <a href="https://example.com/" style="color: #005073; text-decoration: none; font-weight: bold;">
        aquí
        </a>
        </p>
                    </td>
                </tr>
                <!-- Pie -->
                <tr style="background-color: #eeeeee;">
                    <td style="padding: 20px; text-align: center; font-size: 12px; color: #777777;">
                    © 2025 ExampleApp | Este es un mensaje automático, por favor no responda a este correo.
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
