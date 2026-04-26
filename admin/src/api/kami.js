import request from '../utils/request'

// 批量生成卡密
export function batchCreateKamis(data) {
  return request({
    url: '/admin/kamis/batch',
    method: 'post',
    params: data
  })
}

// 获取卡密列表
export function getKamis(params) {
  return request({
    url: '/admin/kamis',
    method: 'get',
    params
  })
}

// 冻结卡密
export function freezeKami(kamiCode) {
  return request({
    url: `/admin/kamis/${kamiCode}/freeze`,
    method: 'put'
  })
}
