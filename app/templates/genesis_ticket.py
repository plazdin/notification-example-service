from datetime import datetime


def genesis_ticket_html(payload: dict) -> str:
    button_block = ""
    if payload["redirect_url"] is not None:
        button_block = f"""
                                <div style="text-align: center; margin-bottom: 20px;">
                                    <a href="{str(payload["redirect_url"])}"
                                    style="display: inline-block; background-color: #005073; color: #ffffff;
                                            text-decoration: none; font-weight: bold; padding: 12px 24px;
                                            border-radius: 5px; font-size: 16px;">
                                        Ver Ticket
                                    </a>
                                </div>
        """

    body = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
        <meta charset="UTF-8">
        <title>Notificación del Sistema Genesis</title>
        </head>
        <body style="margin:0; padding:0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
        <table width="100%" cellpadding="0" cellspacing="0">
            <tr>
                <td align="center" style="padding: 20px 0;">
                    <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
                        <!-- Encabezado -->
                        <tr style="background-color: #005073;">
                            <td style="padding: 20px; color: #ffffff; text-align: center;">
                                <h1 style="margin: 0; font-size: 24px;">Genesis</h1>
                                <p style="margin: 5px 0 0; font-size: 16px;">Notificación automática</p>
                            </td>
                        </tr>
                        <!-- Cuerpo del mensaje -->
                        <tr>
                            <td style="padding: 30px;">
                                <p style="font-size: 16px; color: #333; margin: 0 0 15px;">
                                    {payload["body_message"]}
                                </p>
                                {button_block}
                            </td>
                        </tr>
                        <!-- Pie -->
                        <tr style="background-color: #eeeeee;">
                            <td style="padding: 20px; text-align: center; font-size: 12px; color: #777777;">
                                © {datetime.now().year} ExampleApp | Este es un mensaje automático, por favor no responda a este correo.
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
