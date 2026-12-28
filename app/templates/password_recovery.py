def password_recovery_html(payload: dict) -> str:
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
                                <p style="font-size: 16px; color: #333; margin: 0 0 15px;">
                                    Hemos recibido una solicitud para restablecer tu contraseña.
                                </p>

                                <p style="font-size: 16px; color: #333; margin: 0 0 20px;">
                                    Haz clic en el siguiente enlace para continuar:
                                    <div style="text-align: center; margin-bottom: 20px;">
                                        <a href="{str(payload["password_recovery_url"])}"
                                        style="display: inline-block; background-color: #005073; color: #ffffff;
                                                text-decoration: none; font-weight: bold; padding: 12px 24px;
                                                border-radius: 5px; font-size: 16px;">
                                            🔑 Recuperar contraseña
                                        </a>
                                    </div>
                                </p>

                                <p style="font-size: 14px; color: #666; margin: 0;">
                                    Si no realizaste esta solicitud, puedes ignorar este mensaje.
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
